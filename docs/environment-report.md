# Workspace and environment report

## Workspace state at inspection

- Selected folder: `E:\Python with AI mini project`.
- Initially contained `Copilot Prompt.txt`, `copilot_spec.md`, and `copilot_spec.pdf`; no application code or README existed.
- The folder was not a Git repository.
- Implementation adds the application, tests, documentation, deployment unit, dependency list, and ignore/config templates. No Git repository was initialized, and no commit or public GitHub posting was made.

## Runtime capabilities verified

| Capability | Observed |
|---|---|
| Windows Python | 3.12.10 |
| WSL distribution | Ubuntu |
| Ubuntu Python | 3.14.4 |
| WSL user and home | `logesh`, `/home/logesh` |
| WSL init | systemd is PID 1; `systemctl` is available |
| Ollama model | `llama3.2:3b` appears in the Windows Ollama model list |
| WSL-to-Ollama | Ubuntu WSL successfully read Ollama `/api/tags` on `127.0.0.1:11434` |

The deployment target already had a Linux `.venv` and an empty Git repository; both were preserved. App source and requirements were staged there with Linux source permissions (directories `0755`, files `0644`). The missing `python-dotenv` dependency was installed in that venv, and `app.main` imported successfully. No system-wide Python packages were installed.

## Verification performed

- API startup created both SQLite tables.
- Automated tests used a temporary SQLite database and mocked Ollama HTTP calls.
- The app ran on `127.0.0.1:8000`; CRUD routes and `/docs` were exercised.
- A real `/ai/ask` request reached the local `llama3.2:3b` model and returned 200.
- A record survived stopping and restarting the app with the same temporary SQLite URL.
- The systemd unit is installed root-owned mode `0644`, enabled, and running as `logesh`; its `StateDirectory` is mode `0700` and the database file mode is `0600`.
- Systemd's effective properties confirm the approved restart, journal, filesystem, and privilege settings. `systemd-analyze security` reports exposure `6.9 MEDIUM`.
- Live service CRUD and `/docs` checks passed. The service returned a real AI answer, then recovered from SIGKILL with a new PID and `NRestarts=1`. A temporary record survived the service restart and was removed afterward.

## Not performed

- No Linux OS package installation, WSL configuration changes, or model downloads were performed.
- The API was bound only to loopback; no public network exposure was attempted.
