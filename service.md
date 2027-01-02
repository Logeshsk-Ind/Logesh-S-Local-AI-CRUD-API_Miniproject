# Ubuntu/WSL systemd service

This guide covers [`deploy/local-ai-api.service`](deploy/local-ai-api.service). For copying the project into WSL and preparing its Linux environment, see the [deployment guide](docs/deployment.md).

## Configuration

The included unit runs as `logesh` from `/home/logesh/local-ai-api`, using that directory's `.venv/bin/uvicorn` to start `app.main:app`. It listens only on `127.0.0.1:8000`. It sets `OLLAMA_URL=http://127.0.0.1:11434`, `MODEL_NAME=llama3.2:3b`, and `TIMEOUT=120`.

SQLite data is stored at `/var/lib/local-ai-api/local_ai_api.db`. `StateDirectory=local-ai-api` creates the state directory with mode `0700`; `UMask=0077` restricts newly created files. The unit sends output to journald, uses `Restart=on-failure` with a three-second delay, and enables systemd filesystem and privilege hardening.

The user and absolute paths are specific to the verified WSL setup. If your Linux username or project path differs, update `User`, `WorkingDirectory`, `ExecStart`, and any dependent settings before installing the unit.

## Install, enable, and check

Run these commands in Ubuntu WSL bash. Confirm systemd is PID 1 and the project environment is ready; this repository does not include `requirements.txt`, so use the dependency steps in the [deployment guide](docs/deployment.md).

```bash
cd "$HOME/local-ai-api"
whoami
pwd
test -x .venv/bin/uvicorn
```

For the unit as written, `whoami` should print `logesh` and `pwd` should print `/home/logesh/local-ai-api`. Then install, verify, enable, and start it:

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

The API docs are at `http://127.0.0.1:8000/docs`. Ollama must be running and reachable for AI requests.

## Restart and logs

To restart normally:

```bash
sudo systemctl restart local-ai-api.service
systemctl status --no-pager --full local-ai-api.service
```

To follow or inspect recent logs:

```bash
sudo journalctl -u local-ai-api.service -f
sudo journalctl -u local-ai-api.service --no-pager -n 50
```

To verify automatic recovery, this test intentionally interrupts the service:

```bash
systemctl show local-ai-api.service -p MainPID -p NRestarts
sudo systemctl kill -s SIGKILL local-ai-api.service
sleep 5
systemctl is-active local-ai-api.service
systemctl show local-ai-api.service -p MainPID -p NRestarts
systemctl status --no-pager --full local-ai-api.service
sudo journalctl -u local-ai-api.service --no-pager -n 50
```

Confirm it returns to `active`, `MainPID` changes, and `NRestarts` increases; the journal should show the failed process and restart. This causes a brief outage, so run it only when acceptable. Exact PIDs and restart counts vary.

The unit sets `DATABASE_URL`, `OLLAMA_URL`, `MODEL_NAME`, and `TIMEOUT` directly. After editing the unit, reinstall it, run `sudo systemctl daemon-reload`, then restart the service.
