import httpx
from fastapi import HTTPException

from app.config import settings


async def ask_ollama(question: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=settings.timeout) as client:
            response = await client.post(
                f"{settings.ollama_url}/api/generate",
                json={
                    "model": settings.model_name,
                    "prompt": question,
                    "stream": False,
                },
            )
            response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail=f"Ollama did not respond within {settings.timeout:g} seconds.",
        ) from exc
    except httpx.NetworkError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Cannot connect to Ollama at {settings.ollama_url}; verify it is running.",
        ) from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            detail = (
                f"Ollama could not find model '{settings.model_name}'. "
                f"Verify the model is installed with `ollama list`."
            )
        else:
            detail = f"Ollama returned HTTP {exc.response.status_code} while generating an answer."
        raise HTTPException(status_code=503, detail=detail) from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Ollama returned invalid JSON.") from exc

    answer = payload.get("response") if isinstance(payload, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise HTTPException(status_code=503, detail="Ollama returned no generated answer.")
    return answer
