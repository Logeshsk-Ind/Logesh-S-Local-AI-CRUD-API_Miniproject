# Product requirements: Local AI CRUD API

## Product goal

Provide a beginner-friendly, local service for saving short records and asking questions of a locally installed language model. Data and inference remain on the developer's machine.

## Users and use cases

- A student wants to create, read, replace, and delete notes through a documented HTTP API.
- A student wants to send a question to an Ollama model without a cloud AI account.
- A maintainer wants to run the API locally or as an Ubuntu/WSL systemd service.

## Scope

Included: FastAPI endpoints, SQLite persistence, SQLAlchemy models, Pydantic validation, Ollama generation, automated tests, README and project documentation, and a systemd unit.

Excluded: user accounts, authorization, cloud APIs, Docker, public network access, model downloads, and unrelated features.

## Success criteria

- Record CRUD endpoints return the specified success and not-found codes.
- Invalid or blank text returns 422.
- Successful AI answers are persisted with the model name and UTC creation time.
- Ollama connection/model failures return 503; request timeouts return 504; neither stores a failed answer.
- Tests run without an installed model because Ollama is mocked.
- The application binds to loopback in documented run and service commands.

## Constraints

The model must already be installed in Ollama. A systemd service requires operator-side privileged installation and is not enabled automatically.
