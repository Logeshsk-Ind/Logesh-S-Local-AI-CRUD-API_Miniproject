# Ubuntu/WSL systemd service

This guide covers the systemd unit at [`deploy/local-ai-api.service`](deploy/local-ai-api.service). It runs the API as a local Ubuntu/WSL service; it is separate from running Uvicorn manually in Windows PowerShell or WSL. For copying the project and creating the WSL environment, see [the deployment guide](docs/deployment.md).

## Unit configuration

| Setting | Value | Purpose |
|---|---|---|
| User and working directory | `logesh`, `/home/logesh/local-ai-api` | Runs the Linux virtual environment in the project directory. |
| Start command | `/home/logesh/local-ai-api/.venv/bin/uvicorn app.main:app` | Starts the FastAPI application. |
| Listen address | `127.0.0.1:8000` | Restricts the API to the local machine. |
| SQLite database | `/var/lib/local-ai-api/local_ai_api.db` | Keeps service data in systemd-managed state storage. |
| Ollama configuration | `http://127.0.0.1:11434`, `llama3.2:3b`, timeout `120` seconds | Connects to the local model endpoint with the configured model and timeout. |
| Restart and logs | `Restart=on-failure`, `RestartSec=3`, journal output | Restarts after a failure and sends service output to journald. |
| State/file permissions | state directory mode `0700`, `UMask=0077` | Restricts access to service data and newly created files. |

The unit also enables systemd filesystem and privilege hardening. Its `User`, `WorkingDirectory`, and absolute virtual-environment path are specific to the verified WSL account and project location. If those differ in your installation, edit the unit to match before installing it.

## Install, enable, and check status

Run these commands in **Ubuntu WSL bash**, not Windows PowerShell. First ensure systemd is running as PID 1, the project is at `/home/logesh/local-ai-api`, and its Linux virtual environment has Uvicorn installed. The project does not include a `requirements.txt`; dependency installation steps are in the [deployment guide](docs/deployment.md).

```bash
whoami
cd "$HOME/local-ai-api"
pwd
test -x .venv/bin/uvicorn
```

For this unit as written, `whoami` should print `logesh` and `pwd` should print `/home/logesh/local-ai-api`. If either differs, adjust the unit's user and paths before installing it.

Install the unit with root ownership and read-only-for-others permissions, check its syntax, then enable and start it:

```bash
sudo install -o root -g root -m 0644 \
  "$HOME/local-ai-api/deploy/local-ai-api.service" \
  /etc/systemd/system/local-ai-api.service
sudo systemd-analyze verify /etc/systemd/system/local-ai-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api.service
systemctl is-enabled local-ai-api.service
systemctl is-active local-ai-api.service
systemctl status --no-pager --full local-ai-api.service
```

The API should be available locally at `http://127.0.0.1:8000`; its interactive documentation is at `http://127.0.0.1:8000/docs`. Ollama must be running and reachable at the configured URL for live AI requests.

## Restart and inspect logs

Restart the service normally and inspect its new status:

```bash
sudo systemctl restart local-ai-api.service
systemctl status --no-pager --full local-ai-api.service
```

Follow or inspect recent service logs with:

```bash
sudo journalctl -u local-ai-api.service -f
sudo journalctl -u local-ai-api.service --no-pager -n 50
```

To demonstrate the `Restart=on-failure` policy, the following test intentionally kills the service process. It causes a brief interruption; use it only when that is acceptable:

```bash
systemctl show local-ai-api.service -p MainPID -p NRestarts
sudo systemctl kill -s SIGKILL local-ai-api.service
sleep 5
systemctl is-active local-ai-api.service
systemctl show local-ai-api.service -p MainPID -p NRestarts
systemctl status --no-pager --full local-ai-api.service
sudo journalctl -u local-ai-api.service --no-pager -n 50
```

Confirm the service is active, the new `MainPID` differs from the one before the kill, and `NRestarts` increased. The journal should show the failed process and subsequent restart. Exact PIDs and restart counts depend on the machine's current service history.

## Configuration changes

The unit sets `DATABASE_URL`, `OLLAMA_URL`, `MODEL_NAME`, and `TIMEOUT` directly in its `[Service]` section. The systemd database URL overrides the application's local default and stores data under `/var/lib/local-ai-api`. The directory is created and permissioned by `StateDirectory=local-ai-api`.

To change a unit setting, edit `deploy/local-ai-api.service`, reinstall it using the commands above, run `sudo systemctl daemon-reload`, then restart the service. Keep `ExecStart` and the working directory consistent with the actual Linux project and virtual-environment paths. For application environment-variable behavior and other deployment options, see [the deployment guide](docs/deployment.md) and [configuration reference](docs/ai-integration.md).
