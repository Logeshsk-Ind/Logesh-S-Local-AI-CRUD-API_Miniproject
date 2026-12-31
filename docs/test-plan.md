# Test plan

## Automated coverage

Run `python -m pytest -q` from an activated project environment.

Tests use a new temporary SQLite database per test. Ollama requests use `httpx.MockTransport`, so no model inference is performed by the test suite.

Coverage includes:

- Record list/create/read/replace/delete and 404 behavior.
- Title/content whitespace and length validation.
- UTC timestamp serialization.
- AI request URL, payload, response fields, and successful history persistence.
- Timeout → 504, model missing → 503, connection failure → 503.
- No AI history row after a failed request and blank-question rejection.

## Manual integration checks

Run Uvicorn bound to loopback and exercise every endpoint. Check `/docs`, use Ollama's local `/api/tags` endpoint to confirm model availability, and send one short AI question. The model output is nondeterministic; verify response shape/status, not exact prose.

## Verification completed in this workspace

- Automated suite: 11 tests passed; Starlette emitted a deprecation warning recommending `httpx2` for its test client.
- Live service check on `127.0.0.1:8000`: `/docs` and OpenAPI returned 200; record list/create/read/replace/delete returned expected statuses; a real request to `llama3.2:3b` returned 200.
- A record stored in a temporary SQLite file remained readable after stopping and restarting Uvicorn with the same database URL.
- Installed unit status is enabled/active, unit mode is `0644` root-owned, state directory is `0700`, and SQLite file is `0600`.
- `systemd-analyze security` reported exposure `6.9 MEDIUM`; journal output recorded startup, API calls, SIGKILL, and automatic restart.
- The service restarted from PID 643 to PID 774 after SIGKILL with `NRestarts=1`; the temporary record remained readable afterward, then was deleted and verified absent.
