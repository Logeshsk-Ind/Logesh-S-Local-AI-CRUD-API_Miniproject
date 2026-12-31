# Local AI integration

## Runtime flow

`POST /ai/ask` validates the question, then `app/ai.py` uses `httpx.AsyncClient` to send:

```http
POST {OLLAMA_URL}/api/generate
Content-Type: application/json
```

```json
{"model":"llama3.2:3b","prompt":"Question text","stream":false}
```

The timeout comes from `TIMEOUT` (120 seconds by default). A valid non-empty `response` value becomes the answer and is stored in `ai_history`.

## Configuration

- `OLLAMA_URL`: base URL; default `http://127.0.0.1:11434`
- `MODEL_NAME`: installed Ollama model tag; default `llama3.2:3b`
- `TIMEOUT`: positive number of seconds; default `120`

The model must already exist locally. The API does not download models or call cloud services.

## Failure behavior

- Connection/network error: 503 with a message to verify Ollama.
- Ollama 404: 503 with a message to verify the configured model is installed.
- Other non-success HTTP status or malformed/empty response: 503.
- HTTPX timeout: 504.
- A failed generation is never added to `ai_history`.

Tests replace HTTP transport with deterministic responses and exceptions; they do not require running inference.
