# API specification

Base URL for the documented local run: `http://127.0.0.1:8000`.

## Records

### `GET /records`

Returns an array of records ordered by ID. Empty storage returns `200 []`.

### `GET /records/{id}`

Returns one record (`200`) or `404 {"detail":"Record not found."}`.

### `POST /records`

Request:

```json
{"title":"Project idea","content":"Build a local notes API"}
```

Returns `201` with the record fields: `id`, `title`, `content`, `created_at`, and `updated_at`.

### `PUT /records/{id}`

Replaces both `title` and `content` using the same JSON shape as create. Returns `200` with the updated record, or 404 if absent.

### `DELETE /records/{id}`

Returns `204` with no body, or 404 if absent.

Titles are 1–200 characters; content is 1–5,000 characters. Whitespace-only values are rejected. Invalid bodies return 422.

## AI

### `POST /ai/ask`

Request:

```json
{"question":"Summarize my project notes"}
```

Success response (`200`):

```json
{
  "id": 1,
  "question": "Summarize my project notes",
  "answer": "Generated text from the configured local model.",
  "model": "llama3.2:3b",
  "created_at": "2026-01-01T00:00:00+00:00"
}
```

The sample answer and timestamp are illustrative; generated text and IDs vary. Questions must be 1–2,000 non-blank characters.

| Status | Meaning |
|---:|---|
| 200 | Answer generated and history saved |
| 422 | Invalid or blank question |
| 503 | Ollama unavailable, model missing, or invalid Ollama response |
| 504 | Ollama request timed out |

Failed answers are not written to `ai_history`.
