# Deployment guide

## Choose the correct shell first

The Windows PowerShell prompt looks like `PS C:\...>`. The Ubuntu WSL prompt looks like `logesh@...:...$`. Commands in a PowerShell block must be run in PowerShell; commands in a bash block must be run after entering Ubuntu. In particular, `source`, `python3`, `sudo`, and `systemctl` are Ubuntu/Linux commands, not PowerShell commands.

The project workspace is `E:\Python with AI mini project` in Windows and `/mnt/e/Python with AI mini project` in Ubuntu WSL. The Linux service project is `/home/logesh/local-ai-api`. Always confirm `pwd` before running commands that use relative paths.

## Recommended: Ubuntu WSL bash setup

### 1. Enter Ubuntu from Windows PowerShell

Run this one command in **Windows PowerShell**:

```powershell
wsl.exe -d Ubuntu
```

Wait for an Ubuntu prompt such as `logesh@LAPTOP-...:...$`. Do not paste the following bash commands into the `PS ...>` prompt.

### 2. Copy project files and confirm the Linux working directory

WSL may inherit the Windows terminal's current directory. For example, this workspace opened at `/mnt/c/windows/system32`; do not create a venv or install packages there. Run this block in **Ubuntu WSL bash** to move to Linux home, copy the files from the verified Windows drive mount, and then enter the Linux project directory. It copies only files that are not already present and does not copy the Windows `.venv` or database:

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

For the verified workspace, `whoami` should print `logesh`, the first `pwd` should print `/home/logesh`, and the final `pwd` should print `/home/logesh/local-ai-api`. If those values differ, stop and check the Ubuntu distribution and paths. These commands assume the Windows `E:` drive is mounted at `/mnt/e`, as verified for this setup.

### 3. Create/use the Linux venv and run locally

Still in **Ubuntu WSL bash**, run:

```bash
cd "$HOME/local-ai-api"
pwd
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install fastapi 'uvicorn[standard]' sqlalchemy pydantic httpx python-dotenv pytest
test -e .env || cp .env.example .env
python -m pytest -q
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

The `pwd` output must be `/home/logesh/local-ai-api`. The installed systemd service uses port 8000, so use port 8001 for a manual development server. Open `http://127.0.0.1:8001/docs`. This WSL environment reaches Windows Ollama at `http://127.0.0.1:11434`; `/api/tags` returned HTTP 200 and listed `llama3.2:3b` during verification.

The venv activation and `python -m pip` are intentional: they install dependencies into this project's Linux environment, not Ubuntu's managed system Python. If venv creation reports permission denied or pip reports `externally-managed-environment`, check `pwd`. A path such as `/mnt/c/windows/system32` is the wrong working directory; move to `/home/logesh/local-ai-api`, activate `.venv` again, and use `python -m pip`. Do not use `sudo pip` or `--break-system-packages`.

## Install or inspect the Ubuntu systemd service

Run these commands in **Ubuntu WSL bash**, from the Linux project directory—not from Windows PowerShell:

```bash
cd "$HOME/local-ai-api"
pwd
```

Confirm the output is `/home/logesh/local-ai-api`. The unit is configured for user `logesh`, the Linux venv at `.venv/bin/uvicorn`, and `app.main:app`.

The unit binds to `127.0.0.1:8000`, writes SQLite data to `/var/lib/local-ai-api/local_ai_api.db`, and uses journald. For installation, enablement, status, restart verification, logging, and unit configuration, follow the dedicated [systemd service guide](../service.md).

## Optional: native Windows PowerShell

Use this route only when you want to run the API directly with Windows Python, not the WSL systemd service. Run in **Windows PowerShell**; `Set-Location` is important if your prompt starts at `C:\Users\LOGESH`:

```powershell
Set-Location 'E:\Python with AI mini project'
if (-not (Test-Path .\.venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install fastapi "uvicorn[standard]" sqlalchemy pydantic httpx python-dotenv pytest
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001/docs`. This uses the Windows `.venv`; do not use `source .venv/bin/activate` or the Ubuntu `python3` executable in PowerShell. Port 8001 avoids the WSL systemd service's port 8000.

## Verified Ubuntu/WSL deployment

The installed unit is `/etc/systemd/system/local-ai-api.service`, owned by `root:root` mode `0644`; it is enabled and running as `logesh`. The state directory is `0700` and the SQLite file is `0600`. `systemd-analyze security` reported exposure `6.9 MEDIUM`—a systemd hardening exposure score, not a vulnerability assessment.

Live `/docs` and CRUD checks passed, and `/ai/ask` returned an answer from `llama3.2:3b`. After SIGKILL, systemd restarted the service (`NRestarts=1`); the temporary persistence-test record survived the restart, was then deleted, and returned 404 when checked again. Journal output recorded startup, requests, SIGKILL, and automatic restart.

### Later WSL setup and restart check

The user reported that the first WSL attempt began in `/mnt/c/windows/system32`, which caused venv creation and relative file commands to target the wrong directory. The successful follow-up copied the workspace files to `~/local-ai-api`, created and activated that directory's `.venv`, and installed the project dependencies there. A read-only check independently confirmed the Linux venv executable and that `app.main` imports from the deployment directory.

The user then reported another SIGKILL restart, with the terminal showing `active`, `MainPID=1035`, and `NRestarts=2`. A read-only systemd/journal check independently observed the same active PID and restart count, with journal entries showing PID 774 killed and systemd starting the replacement process. No service configuration change was needed.
