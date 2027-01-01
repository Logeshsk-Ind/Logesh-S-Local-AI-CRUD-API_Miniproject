# API specification

Base URL for the documented local run: `http://127.0.0.1:8000`.

## Health

### `GET /health`

Returns `200 {"status":"ok"}` while the application process is serving requests.

## Notes and records

The student-guide `/notes` paths and the original `/records` paths are aliases to the same table and behavior. Both route families accept and return the same JSON.

### `GET /notes` and `GET /records`

Returns an array of records ordered by ID. Empty storage returns `200 []`.

### `GET /notes/{id}` and `GET /records/{id}`

Returns one record (`200`) or `404 {"detail":"Record not found."}`.

### `POST /notes` and `POST /records`

Request:

```json
{"title":"Project idea","content":"Build a local notes API"}
```

Returns `201` with the record fields: `id`, `title`, `content`, `created_at`, and `updated_at`.

### `PUT /notes/{id}` and `PUT /records/{id}`

Replaces both `title` and `content` using the same JSON shape as create. Returns `200` with the updated record, or 404 if absent.

### `DELETE /notes/{id}` and `DELETE /records/{id}`

Returns `204` with no body, or 404 if absent.

Titles are 1–200 characters; content is 1–5,000 characters. Whitespace-only values are rejected. Invalid bodies return 422.

## AI question and history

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

### `GET /ai/history`

Returns successful AI interactions from `ai_history`, ordered by insertion ID:

```json
[
  {
    "id": 1,
    "question": "Summarize my project notes",
    "answer": "Generated text from the configured local model.",
    "model": "llama3.2:3b",
    "created_at": "2026-01-01T00:00:00+00:00"
  }
]
```

The list is empty (`200 []`) before a successful AI answer has been saved. Entries are only added after Ollama returns a non-empty answer.
