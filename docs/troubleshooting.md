# Troubleshooting

## `ModuleNotFoundError`

Activate the project's virtual environment and install the documented dependencies with `python -m pip install fastapi 'uvicorn[standard]' sqlalchemy pydantic httpx python-dotenv pytest`. This repository does not currently include a `requirements.txt`.

## Port 8000 is already in use

Stop the other local process or choose another port in the Uvicorn command. If changing the systemd port, update both its `ExecStart` and the client URL.

## `POST /ai/ask` returns 503

- Confirm Ollama is running.
- Check that `OLLAMA_URL` is the base URL, normally `http://127.0.0.1:11434`.
- Run `ollama list` and ensure `MODEL_NAME` exactly matches an installed tag.
- When using Ubuntu/WSL with Windows Ollama, verify the WSL localhost bridge with `curl http://127.0.0.1:11434/api/tags`.

## `POST /ai/ask` returns 504

The model did not respond before `TIMEOUT`. Check Ollama load and increase `TIMEOUT` if a longer local inference is acceptable.

## SQLite file appears in an unexpected folder

The relative default `sqlite:///./local_ai_api.db` is relative to the process working directory. Start the app from the project directory or set an absolute `DATABASE_URL`.

## systemd service fails to start

Confirm the unit's `User`, `WorkingDirectory`, and absolute `.venv/bin/uvicorn` path exist. Check `systemctl status local-ai-api` and `journalctl -u local-ai-api`. Reload systemd after editing the unit.
