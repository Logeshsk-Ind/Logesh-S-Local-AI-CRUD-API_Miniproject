# Local AI CRUD API

Local AI CRUD API stores notes in SQLite and exposes a FastAPI service for note operations and questions to a locally running Ollama model.
It keeps inference local, uses no cloud AI, and does not include login or Docker.

**Project name:** Local AI CRUD API

**Project owner:** Logeshsk-Ind

**Model:** Ollama `llama3.2:3b`. It was selected to meet the local-only/no-cloud requirement and because the 3B model was already installed in the verified WSL environment. A real response was verified there; generated answers vary.

## Project challenge and resolution

The first WSL shell inherited `/mnt/c/windows/system32` as its working directory. Relative project files were therefore missing and venv creation failed; using system Python also triggered Ubuntu's externally-managed-environment protection. The fix was to `cd "$HOME"`, copy the source into `~/local-ai-api`, create and activate that directory's Linux `.venv`, and install dependencies through `python -m pip` inside the venv. The exact shell-specific steps are in [the deployment guide](docs/deployment.md).

## Requirements

- Python 3.12 or newer
- Ollama running locally with `llama3.2:3b` available for `/ai/ask`
- Windows, Linux, or WSL for local development; systemd service instructions target Ubuntu/WSL
- Python dependencies are installed directly in the virtual environment; this repository does not currently include a `requirements.txt`.

## Native Windows setup (Windows PowerShell)

Run this block in **Windows PowerShell**, from any starting directory. It explicitly changes to the verified project folder and uses only the project's Windows virtual environment:

```powershell
Set-Location 'E:\Python with AI mini project'
if (-not (Test-Path .\.venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install fastapi "uvicorn[standard]" sqlalchemy pydantic httpx python-dotenv pytest
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001/docs`. Port 8001 avoids colliding with the installed WSL systemd service on port 8000. This Windows-native run uses the Windows `.venv`; it is separate from the Ubuntu/WSL environment below.

## Ubuntu WSL setup and run (bash)

Do not paste the following Linux commands into Windows PowerShell. First, from **Windows PowerShell**, enter Ubuntu:

```powershell
wsl.exe -d Ubuntu
```

Wait for the Ubuntu bash prompt (for example, `logesh@LAPTOP-...:...$`). Then run the following blocks **inside that Ubuntu shell**. The first block confirms the Linux account and safely copies project files into the Linux home directory without replacing files already there:

```bash
whoami
cd "$HOME"
pwd
SOURCE="/mnt/e/Python with AI mini project"
DEST="$HOME/local-ai-api"
mkdir -p "$DEST"
for entry in app tests docs deploy; do
  if [ ! -e "$DEST/$entry" ]; then cp -r "$SOURCE/$entry" "$DEST/"; fi
done
for entry in README.md service.md .env.example .gitignore; do
  if [ ! -e "$DEST/$entry" ]; then cp "$SOURCE/$entry" "$DEST/"; fi
done
cd "$HOME/local-ai-api"
pwd
```

WSL can start in a directory inherited from Windows, such as `/mnt/c/windows/system32`. The first `pwd` should print `/home/logesh`; the final `pwd` should print `/home/logesh/local-ai-api`. `whoami` should print `logesh`. The `cd "$HOME"` above moves to Linux home before setup; never create a venv or install packages from the inherited Windows directory. If these values differ, stop and check the Ubuntu distribution and paths before continuing. These are **Ubuntu bash** commands; `source` is not a PowerShell command.

Still in Ubuntu bash, prepare and run the Linux environment:

```bash
cd "$HOME/local-ai-api"
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install fastapi 'uvicorn[standard]' sqlalchemy pydantic httpx python-dotenv pytest
test -e .env || cp .env.example .env
python -m pytest -q
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001/docs`. The installed systemd service uses port 8000, so the manual development server uses port 8001. In WSL, Ollama is configured at `http://127.0.0.1:11434`; access to that Windows Ollama endpoint and the `llama3.2:3b` model were verified in this workspace.

If `python3 -m venv .venv` reports permission denied or pip reports `externally-managed-environment`, check `pwd`. A path such as `/mnt/c/windows/system32` is the wrong working directory; run `cd "$HOME/local-ai-api"`, activate with `source .venv/bin/activate`, and use `python -m pip ...`. Do not use `sudo pip` or `--break-system-packages`.

If Ollama runs on Windows while the API runs in WSL, set `OLLAMA_URL=http://127.0.0.1:11434`. WSL localhost access was verified in this workspace. Check the installed model with `ollama list`; do not pull it if you do not want to download model data.

The systemd unit overrides the database URL to `/var/lib/local-ai-api/local_ai_api.db`; systemd creates that state directory with mode `0700`. `UMask=0077` makes the database file private to the service user.

## Configuration

Copy `.env.example` to `.env` and adjust values if needed:

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./local_ai_api.db` | SQLAlchemy database URL |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Base URL for the local Ollama server |
| `MODEL_NAME` | `llama3.2:3b` | Installed model tag sent to Ollama |
| `TIMEOUT` | `120` | Ollama request timeout in seconds |

The API reads `.env` at startup and environment variables take precedence.

## API

| Method | Path | Success | Description |
|---|---|---:|---|
| `GET` | `/health` | 200 | Liveness response |
| `GET` | `/notes` or `/records` | 200 | List records |
| `GET` | `/notes/{id}` or `/records/{id}` | 200 | Get one record; 404 if missing |
| `POST` | `/notes` or `/records` | 201 | Create a record |
| `PUT` | `/notes/{id}` or `/records/{id}` | 200 | Replace a record; 404 if missing |
| `DELETE` | `/notes/{id}` or `/records/{id}` | 204 | Delete a record; 404 if missing |
| `POST` | `/ai/ask` | 200 | Ask the local model; 422 for invalid input, 503 if unavailable, 504 on timeout |
| `GET` | `/ai/history` | 200 | List successful saved questions and answers |

Record titles must contain 1–200 non-blank characters and content 1–5,000. Questions must contain 1–2,000 non-blank characters. Timestamps are UTC. See [the API specification](docs/api-spec.md) for request and response examples.

## Student guide evidence checklist

The guide asks for five genuine runtime screenshots. The files below are present, but screenshots 1 and 3 do not yet satisfy their evidence requirements and are marked for replacement. Do not treat those images as completed evidence, use mocked test output, or edit screenshots to invent runtime results.

| # | Evidence file | Status |
|---|---|---|
| 1 | [`screenshots/01-model-list-and-response.png`](screenshots/01-model-list-and-response.png) | **Awaiting user replacement.** The current image shows service status and AI history; it does not show `ollama list` with `llama3.2:3b` and a real `ollama run llama3.2:3b ...` response. |
| 2 | [`screenshots/02-notes-crud.png`](screenshots/02-notes-crud.png) | **Captured.** Swagger UI shows a real `POST /notes` response with HTTP 201. |
| 3 | [`screenshots/03-ai-history.png`](screenshots/03-ai-history.png) | **Awaiting user replacement.** The current image shows a live HTTP 200 `/ai/ask`, but not the matching `/ai/history` entry; its displayed answer does not demonstrate a useful response to the question. |
| 4 | [`screenshots/04-service-restart.png`](screenshots/04-service-restart.png) | **Captured.** Shows the service enabled and active after SIGKILL, with a new MainPID and `NRestarts=1`. |
| 5 | [`screenshots/05-service-journal.png`](screenshots/05-service-journal.png) | **Captured.** Shows API requests, the SIGKILL, and systemd's restart entries. |

Replace screenshots 1 and 3 with new, unaltered captures from the real Ollama/API runtime. The Ollama API was unavailable for the earlier AI-history capture, so do not claim screenshot 3 is complete. Follow [the demo guide](docs/demo.md) for endpoint steps and [the deployment guide](docs/deployment.md) for shell-specific setup.

## Tests (Windows PowerShell)

```powershell
Set-Location 'E:\Python with AI mini project'
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use a temporary SQLite database and mock the Ollama HTTP call; they do not depend on running inference.

## Ubuntu/WSL systemd service

The included systemd unit's configuration, install/enable/status commands, restart check, and journal commands are documented in [service.md](service.md). For copying the project into WSL and other deployment options, see the [deployment guide](docs/deployment.md). The verified deployment observations are in the [environment report](docs/environment-report.md).

## Project documentation

The `docs/` directory includes the product and requirements documents, architecture, API and database designs, AI integration and security notes, test plan, deployment guide, roadmap, learning guide, troubleshooting, viva questions, and demo script.

The verified workspace/runtime details are recorded in [the environment report](docs/environment-report.md).
