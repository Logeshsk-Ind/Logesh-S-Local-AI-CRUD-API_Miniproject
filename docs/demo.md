# Demo script

## Prepare

1. Start Ollama and confirm the configured model is installed with `ollama list`.
2. From the project directory, activate the virtual environment and run the API on `127.0.0.1:8000`.
3. Open `http://127.0.0.1:8000/docs`.

## Demonstrate records

1. `GET /health` to show `{"status":"ok"}`.
2. `GET /notes` to show the current list.
3. `POST /notes` with `{"title":"Demo note","content":"Created through the API"}`.
4. `GET /notes/{id}` using the returned ID.
5. `PUT /notes/{id}` with a replacement title and content.
6. `DELETE /notes/{id}`, then show that another read returns 404.
7. Optionally show that `/records` is a backward-compatible alias for the same data.

## Demonstrate validation and AI

1. Submit a whitespace-only title and show the 422 response.
2. Submit `POST /ai/ask` with `{"question":"Summarize the purpose of this API."}`.
3. Point out the `id`, question, generated answer, model, and UTC timestamp. Generated wording varies.
4. Submit `GET /ai/history` and locate the just-created question and answer.
5. If Ollama is stopped or unavailable, an AI request should return 503; if it times out, it should return 504. Do not claim either behavior unless observed during a live check or test.

## Wrap up

Run the automated tests and show the SQLite file is local and ignored by Git. Systemd installation and restart demonstrations require the operator to run the privileged commands in [deployment.md](deployment.md).

## Student-guide evidence screenshots

The README lists five required evidence images. They are not included until captured from genuine runtime output. Do not use test mocks or invented text as screenshots:

1. `screenshots/01-model-list-and-response.png`: installed Ollama model tag and a real response.
2. `screenshots/02-notes-crud.png`: health check and successful notes create/read/update/delete responses.
3. `screenshots/03-ai-history.png`: a real `/ai/ask` response and the matching persisted `/ai/history` entry.
4. `screenshots/04-service-restart.png`: enabled/active systemd status after SIGKILL, including the replacement PID and restart count.
5. `screenshots/05-service-journal.png`: journal entries for requests, kill, and automatic restart.

Capture evidence only from actual outputs. In particular, a successful `/ai/ask` screenshot must contain a live model response; the API may be unavailable if Ollama is not running.
