from collections.abc import Iterator
from datetime import datetime, timedelta
import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db, make_engine
from app.main import app
from app.models import AIHistory


@pytest.fixture
def api(tmp_path: Path) -> Iterator[tuple[TestClient, sessionmaker]]:
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(bind=engine)
    test_sessions = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        with test_sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client, test_sessions
    client.close()
    app.dependency_overrides.clear()
    engine.dispose()


def test_record_crud_and_utc_timestamps(api: tuple[TestClient, sessionmaker]) -> None:
    client, _ = api
    assert client.get("/records").json() == []

    created = client.post("/records", json={"title": "Plan", "content": "Write API"})
    assert created.status_code == 201
    record = created.json()
    record_id = record["id"]
    assert record["title"] == "Plan"
    assert datetime.fromisoformat(record["created_at"]).utcoffset() == timedelta(0)
    assert datetime.fromisoformat(record["updated_at"]).utcoffset() == timedelta(0)

    assert client.get(f"/records/{record_id}").json()["content"] == "Write API"
    replaced = client.put(
        f"/records/{record_id}", json={"title": "Done", "content": "API is written"}
    )
    assert replaced.status_code == 200
    assert replaced.json()["title"] == "Done"
    assert [item["id"] for item in client.get("/records").json()] == [record_id]

    assert client.delete(f"/records/{record_id}").status_code == 204
    assert client.get(f"/records/{record_id}").status_code == 404


def test_health_and_notes_aliases_share_record_storage(
    api: tuple[TestClient, sessionmaker],
) -> None:
    client, _ = api
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/notes").json() == []

    created = client.post("/notes", json={"title": "Guide note", "content": "Shared storage"})
    assert created.status_code == 201
    record_id = created.json()["id"]
    assert client.get(f"/records/{record_id}").json()["content"] == "Shared storage"

    replaced = client.put(
        f"/notes/{record_id}", json={"title": "Updated note", "content": "Same database"}
    )
    assert replaced.status_code == 200
    assert client.get("/records").json()[0]["title"] == "Updated note"
    assert client.delete(f"/notes/{record_id}").status_code == 204
    assert client.get(f"/records/{record_id}").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"title": " ", "content": "valid"},
        {"title": "valid", "content": "\t"},
        {"title": "x" * 201, "content": "valid"},
        {"title": "valid", "content": "x" * 5001},
    ],
)
def test_record_validation_returns_422(
    api: tuple[TestClient, sessionmaker], payload: dict[str, str]
) -> None:
    client, _ = api
    assert client.post("/records", json=payload).status_code == 422


def test_missing_record_update_and_delete_return_404(
    api: tuple[TestClient, sessionmaker],
) -> None:
    client, _ = api
    assert client.put("/records/99", json={"title": "x", "content": "y"}).status_code == 404
    assert client.delete("/records/99").status_code == 404


def install_ollama_mock(monkeypatch: pytest.MonkeyPatch, handler) -> None:
    original_client = httpx.AsyncClient

    def client_factory(*args, **kwargs):
        return original_client(transport=httpx.MockTransport(handler), *args, **kwargs)

    monkeypatch.setattr("app.ai.httpx.AsyncClient", client_factory)


def history_count(session_factory: sessionmaker) -> int:
    with session_factory() as session:
        return session.scalar(select(func.count()).select_from(AIHistory)) or 0


def test_ai_ask_saves_successful_answer(
    api: tuple[TestClient, sessionmaker], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, session_factory = api
    assert client.get("/ai/history").json() == []

    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "http://127.0.0.1:11434/api/generate"
        assert json.loads(request.content) == {
            "model": "llama3.2:3b",
            "prompt": "Summarize my note",
            "stream": False,
        }
        return httpx.Response(200, json={"response": "A concise summary."})

    install_ollama_mock(monkeypatch, handler)
    response = client.post("/ai/ask", json={"question": "Summarize my note"})

    assert response.status_code == 200
    result = response.json()
    assert result["answer"] == "A concise summary."
    assert result["model"] == "llama3.2:3b"
    assert datetime.fromisoformat(result["created_at"]).utcoffset() == timedelta(0)
    assert history_count(session_factory) == 1
    history = client.get("/ai/history")
    assert history.status_code == 200
    assert history.json() == [result]


def test_ai_timeout_returns_504_without_saving_history(
    api: tuple[TestClient, sessionmaker], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, session_factory = api

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    install_ollama_mock(monkeypatch, handler)
    response = client.post("/ai/ask", json={"question": "A valid question"})

    assert response.status_code == 504
    assert "did not respond" in response.json()["detail"]
    assert history_count(session_factory) == 0


def test_ai_unavailable_returns_503_without_saving_history(
    api: tuple[TestClient, sessionmaker], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, session_factory = api

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model not found"})

    install_ollama_mock(monkeypatch, handler)
    response = client.post("/ai/ask", json={"question": "A valid question"})

    assert response.status_code == 503
    assert "could not find model" in response.json()["detail"]
    assert history_count(session_factory) == 0


def test_ai_connection_error_returns_503_without_saving_history(
    api: tuple[TestClient, sessionmaker], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, session_factory = api

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    install_ollama_mock(monkeypatch, handler)
    response = client.post("/ai/ask", json={"question": "A valid question"})

    assert response.status_code == 503
    assert "verify it is running" in response.json()["detail"]
    assert history_count(session_factory) == 0


def test_ai_rejects_blank_question(
    api: tuple[TestClient, sessionmaker],
) -> None:
    client, session_factory = api
    assert client.post("/ai/ask", json={"question": " \n "}).status_code == 422
    assert client.post("/ai/ask", json={"question": "x" * 2001}).status_code == 422
    assert history_count(session_factory) == 0
