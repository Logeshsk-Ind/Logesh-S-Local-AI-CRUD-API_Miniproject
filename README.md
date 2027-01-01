# Local AI CRUD API

A small, local-only notes API backed by SQLite. It supports CRUD operations and can send a question to a locally running Ollama model. It has no login system, cloud AI calls, or Docker setup.

**Project owner:** Logeshsk-Ind

**Model:** Ollama `llama3.2:3b`, selected to meet the local-only/no-cloud requirement while using the installed 3B model. Its presence and a real response were verified in the documented WSL environment; generated answers vary.

## Project challenge and resolution

The first WSL shell inherited `/mnt/c/windows/system32` as its working directory. Relative project files were therefore missing and venv creation failed; using system Python also triggered Ubuntu's externally-managed-environment protection. The fix was to `cd "$HOME"`, copy the source into `~/local-ai-api`, create and activate that directory's Linux `.venv`, and install dependencies through `python -m pip` inside the venv. The exact shell-specific steps are in [the deployment guide](docs/deployment.md).

## Requirements

- Python 3.12 or newer
- Ollama running locally with `llama3.2:3b` available for `/ai/ask`
- Windows, Linux, or WSL for local development; systemd service instructions target Ubuntu/WSL

## Native Windows setup (Windows PowerShell)

Run this block in **Windows PowerShell**, from any starting directory. It explicitly changes to the verified project folder and uses only the project's Windows virtual environment:

```powershell
Set-Location 'E:\Python with AI mini project'
if (-not (Test-Path .\.venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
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
for entry in requirements.txt README.md .env.example .gitignore; do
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
python -m pip install -r requirements.txt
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

The guide requests these five genuine runtime screenshots. Screenshot 2 is included: it shows the actual Swagger UI `POST /notes` request and HTTP 201 response from the updated application running locally on port 8001. This is a temporary local API run, not the older application currently installed under WSL systemd. The other screenshots are still pending:

1. `01-model-list-and-response.png`: terminal output from `ollama list` showing `llama3.2:3b`, plus a real `ollama run llama3.2:3b ...` response.
2. [`02-notes-crud.png`](screenshots/02-notes-crud.png): `/docs` with a successful `/notes` create response.
3. `03-ai-history.png`: a live `/ai/ask` success and `/ai/history` response containing that same question and answer.
4. `04-service-restart.png`: `systemctl status` after restart, showing enabled/active and the new MainPID.
5. `05-service-journal.png`: `journalctl -u local-ai-api` showing API requests and the SIGKILL/automatic restart entries.

The Ollama API was unreachable during capture, so screenshots 1 and 3 could not be taken. The current WSL service is an older deployment and had no current restart evidence; screenshots 4 and 5 have not been captured. Do not use mocked test output as live screenshots. Follow [the demo guide](docs/demo.md) for the matching endpoints and [the deployment guide](docs/deployment.md) for shell-specific commands.

## Tests (Windows PowerShell)

```powershell
Set-Location 'E:\Python with AI mini project'
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use a temporary SQLite database and mock the Ollama HTTP call; they do not depend on running inference.

## Ubuntu/WSL systemd service

Run every command in this section in **Ubuntu WSL bash**, not Windows PowerShell. Enter Ubuntu as shown above, then confirm the working directory before running service commands:

```bash
cd "$HOME/local-ai-api"
pwd
```

The `pwd` output must be `/home/logesh/local-ai-api`. The Windows `.venv` must not be copied into WSL; the Linux venv is `.venv` under this directory. If this is a fresh setup, complete the WSL setup/copy commands above first.

The unit targets the verified WSL user `logesh` and runs the Linux venv's Uvicorn executable. With Windows Ollama running and reachable from WSL, install or refresh the unit:

```bash
sudo install -o root -g root -m 0644 "$HOME/local-ai-api/deploy/local-ai-api.service" /etc/systemd/system/local-ai-api.service
sudo systemd-analyze verify /etc/systemd/system/local-ai-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
systemctl status --no-pager --full local-ai-api
journalctl -u local-ai-api --no-pager -n 50
```

This unit keeps source/home read-only, writes SQLite state under `/var/lib/local-ai-api`, restricts privileges, and sends service output to the journal. To check the configured restart policy after installation:

```bash
sudo systemctl kill -s SIGKILL local-ai-api
sleep 5
systemctl show local-ai-api -p ActiveState -p MainPID -p NRestarts
systemctl status --no-pager --full local-ai-api
```

The unit is installed and enabled in the verified Ubuntu WSL instance. Live CRUD, `/docs`, and a real local-model request succeeded; the service restarted after SIGKILL, and database persistence across that restart was verified. See [deployment notes](docs/deployment.md) for the observed checks and security analysis.

## Project documentation

The `docs/` directory includes the product and requirements documents, architecture, API and database designs, AI integration and security notes, test plan, deployment guide, roadmap, learning guide, troubleshooting, viva questions, and demo script.

The verified workspace/runtime details are recorded in [the environment report](docs/environment-report.md).
