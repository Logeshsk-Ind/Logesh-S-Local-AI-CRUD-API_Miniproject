# Architecture

## Overview

```mermaid
flowchart LR
    Client[Local API client] --> API[FastAPI app]
    API --> Schemas[Pydantic validation]
    API --> DBSession[SQLAlchemy session]
    DBSession --> SQLite[(SQLite)]
    API --> OllamaClient[Async HTTPX client]
    OllamaClient --> Ollama[Local Ollama]
    API --> History[AI history persistence]
    History --> SQLite
```

## Responsibilities

- `app/main.py`: application lifespan and HTTP routes.
- `app/config.py`: environment and `.env` settings.
- `app/database.py`: SQLAlchemy engine, session dependency, metadata, and UTC timestamp handling.
- `app/models.py`: `records` and `ai_history` tables.
- `app/schemas.py`: request validation and response serialization.
- `app/ai.py`: asynchronous Ollama request and failure translation.
- `tests/test_api.py`: endpoint behavior using a temporary SQLite database and a mocked HTTP transport.

## Guide-compatible endpoints

`/notes` and the original `/records` routes are aliases implemented by the same FastAPI handlers and share the same `records` table. `/health` provides a lightweight liveness response. `/ai/history` reads successful saved interactions from `ai_history` in insertion order.

## Request flows

### Record write

The request is validated by Pydantic, handled by a route, written through a request-scoped SQLAlchemy session, and serialized as JSON. Database timestamps are generated in UTC.

### AI question

Pydantic validates the question. The async HTTPX client posts to Ollama with `stream: false` and the configured timeout. The API writes history only after receiving a non-blank answer. Network/model errors become 503; timeout becomes 504.

## Deployment boundary

The service is configured to bind to `127.0.0.1:8000`. It calls a local Ollama endpoint and stores data in a local SQLite file. The systemd unit is an installation template for the verified WSL user and home path; enabling it requires operator action.
