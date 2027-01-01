# Software requirements specification

## Functional requirements

1. On startup, create the `records` and `ai_history` tables if absent.
2. Provide `GET /health` as a liveness endpoint.
3. Store each record's integer ID, title, content, and UTC created/updated timestamps.
4. Implement list, read-by-ID, create, full replacement, and delete operations at both `/notes` and the backward-compatible `/records` routes; both route families share one table.
5. Reject titles outside 1–200 characters, content outside 1–5,000 characters, and questions outside 1–2,000 characters. Reject values containing only whitespace.
6. Send AI prompts to Ollama's `/api/generate` endpoint asynchronously with `stream: false`.
7. Persist successful AI questions and answers with the selected model and UTC timestamp, and expose them through `GET /ai/history`.
8. Return 503 for Ollama connectivity/model errors and 504 for timeouts; do not persist failures.

## Interface requirements

- JSON request and response bodies.
- Invalid payloads use FastAPI/Pydantic 422 responses.
- Missing record IDs use 404.
- The AI response contains `id`, `question`, `answer`, `model`, and `created_at`.

## Quality and operational requirements

- SQLite is the default storage engine; the SQLAlchemy URL is configurable.
- Ollama URL, model, and timeout are configurable by environment.
- Default API host is loopback in the documented Uvicorn and systemd commands.
- Automated tests use a temporary database and mock Ollama.
- No credentials, database files, or `.env` files belong in source control.
