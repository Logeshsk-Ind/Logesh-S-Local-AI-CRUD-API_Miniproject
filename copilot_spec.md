# Build Spec: Local AI CRUD API

## 1. Setup commands (you run these, not Copilot)

### A. Windows CMD, run as Administrator
```
wsl --install -d Ubuntu
```
Restart your PC. Open Ubuntu once and make a username and password.
Then open CMD again:
```
winget install -e --id Microsoft.VisualStudioCode
```
Close CMD, open a new one:
```
code --install-extension ms-vscode-remote.remote-wsl
wsl -d Ubuntu
```

### B. Inside Ubuntu (same window, after the last command)
These are Linux commands. They will not work in plain CMD.
```
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-venv python3-pip git curl zstd
ps -p 1 -o comm=
```
If it prints `systemd`, skip the next block. If not, run:
```
printf '\n[boot]\nsystemd=true\n' | sudo tee -a /etc/wsl.conf
exit
wsl --shutdown
wsl -d Ubuntu
```

### C. Ollama and Llama (inside Ubuntu)
```
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2:3b
ollama run llama3.2:3b "Say hello"
```

### D. Project folder (inside Ubuntu)
Change YOUR_NAME to your Windows user folder name.
```
mkdir -p ~/local-ai-api && cd ~/local-ai-api
cp /mnt/c/Users/YOUR_NAME/Downloads/copilot_spec.md SPEC.md
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy pydantic httpx pytest
git init
code .
```
In VS Code, sign in to GitHub. Open Copilot Chat and pick Agent mode.

## 2. Prompt to paste into Copilot
```
Read SPEC.md fully. Build the project in sections 3 to 9.
Work in the phases in section 8, in order. After each phase,
run the tests, fix failures, and tell me what changed.
Then continue to the next phase without waiting for me.
Stop and ask only for sudo, deleting files, or a real blocker.
Do not add features that are not in SPEC.md.
Never say something works unless you ran it. Show the output.
Skip section 1, I have already done the setup.
At the end, explain each file in simple English and ask me
5 questions about the code.
```

## 3. Goal and stack
A local API that stores notes and answers questions with a local Llama model.
Python, FastAPI, Uvicorn, SQLite, SQLAlchemy, Pydantic, HTTPX, Pytest, Ollama.
Model: llama3.2:3b. No cloud APIs. No Docker. No login system.

## 4. Files
```
local-ai-api/
  app/__init__.py
  app/main.py        routes and startup
  app/config.py      settings from environment variables
  app/database.py    engine and session
  app/models.py      database tables
  app/schemas.py     Pydantic request and response models
  app/ai.py          Ollama client
  tests/test_api.py
  deploy/local-ai-api.service
  requirements.txt
  .gitignore
  README.md
```

## 5. Database
- records: id, title, content, created_at, updated_at
- ai_history: id, question, answer, model, created_at
- Create tables at startup. Use UTC times. Do not commit the .db file.

## 6. API
| Method | Path | Result |
|---|---|---|
| GET | /records | 200, list |
| GET | /records/{id} | 200 or 404 |
| POST | /records | 201 |
| PUT | /records/{id} | 200 or 404, replaces title and content |
| DELETE | /records/{id} | 204 or 404 |
| POST | /ai/ask | 200, 422, 503 or 504 |

- title: 1 to 200 characters. content: 1 to 5000 characters.
- question: 1 to 2000 characters. Blank text is rejected with 422.

## 7. AI rules
- Call POST http://127.0.0.1:11434/api/generate with stream set to false.
- Use async HTTPX. Timeout is 120 seconds.
- OLLAMA_URL, MODEL_NAME, TIMEOUT and DATABASE_URL can be set by environment.
- Ollama down or model missing: 503 with a clear message.
- Timeout: 504. Do not save failed answers.
- Response fields: id, question, answer, model, created_at.

## 8. Phases
1. Project files, config, database.
2. CRUD routes and their tests.
3. /ai/ask and its tests. Mock Ollama in tests. Use a temporary database.
4. systemd service file and README.
5. Run the real app and call every endpoint once.

## 9. Service and done checklist
The service file must set User, WorkingDirectory, and the full path to
.venv/bin/uvicorn. Run app.main:app on 127.0.0.1 port 8000.
Use Restart=on-failure and RestartSec=3. Find the username with whoami.

- All tests pass.
- Data is still there after a restart.
- Stopping Ollama gives 503, not a crash.
- Service restarts after it is killed.
- Logs show in journalctl.
- README has setup, run, test and service steps.

## 10. Service commands (run after Copilot finishes)
```
cd ~/local-ai-api
sudo cp deploy/local-ai-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
systemctl status local-ai-api
journalctl -u local-ai-api -f
```
Press Ctrl+C to leave the logs. Then test auto restart:
```
sudo systemctl kill -s SIGKILL local-ai-api
sleep 5
systemctl status local-ai-api
```
Open http://127.0.0.1:8000/docs in your browser to try the API.
