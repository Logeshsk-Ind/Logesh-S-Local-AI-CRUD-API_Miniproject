# Demo script

## Prepare

1. Start Ollama and confirm the configured model is installed with `ollama list`.
2. From the project directory, activate the virtual environment and run the API on `127.0.0.1:8000`.
3. Open `http://127.0.0.1:8000/docs`.

## Demonstrate records

1. `GET /records` to show the current list.
2. `POST /records` with `{"title":"Demo note","content":"Created through the API"}`.
3. `GET /records/{id}` using the returned ID.
4. `PUT /records/{id}` with a replacement title and content.
5. `DELETE /records/{id}`, then show that another read returns 404.

## Demonstrate validation and AI

1. Submit a whitespace-only title and show the 422 response.
2. Submit `POST /ai/ask` with `{"question":"Summarize the purpose of this API."}`.
3. Point out the `id`, question, generated answer, model, and UTC timestamp. Generated wording varies.
4. If Ollama is stopped or unavailable, an AI request should return 503; if it times out, it should return 504. Do not claim either behavior unless observed during a live check or test.

## Wrap up

Run the automated tests and show the SQLite file is local and ignored by Git. Systemd installation and restart demonstrations require the operator to run the privileged commands in [deployment.md](deployment.md).
