# Demo script

## Prepare

1. Start Ollama and confirm the configured model is installed with `ollama list`.
2. Start the systemd service using [service.md](../service.md), or run Uvicorn manually on `127.0.0.1:8001` from the project environment.
3. Open `/docs` on the port used above (`8000` for systemd or `8001` for the manual run).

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

Run the automated tests and show the SQLite file is local and ignored by Git. Systemd installation and restart demonstrations require the operator to run the privileged commands in [service.md](../service.md).

## Student-guide evidence screenshots

The five evidence files are listed in the README. The current status is:

1. `screenshots/01-model-list-and-response.png` exists but is **awaiting user replacement**: it currently shows service status/history, not `ollama list` and a real `ollama run` response.
2. `screenshots/02-notes-crud.png` shows a real Swagger `POST /notes` response with HTTP 201.
3. `screenshots/03-ai-history.png` exists but is **awaiting user replacement**: it lacks the matching persisted `/ai/history` entry and the displayed answer does not demonstrate a useful response to the question.
4. `screenshots/04-service-restart.png` shows the active/enabled unit after SIGKILL with a changed PID and increased restart count.
5. `screenshots/05-service-journal.png` shows API requests, SIGKILL, and the automatic restart in the journal.

Do not use test mocks or invented text as screenshots. Capture replacements only from actual Ollama/API output; a successful `/ai/ask` screenshot must contain a real model response and the matching history entry.
