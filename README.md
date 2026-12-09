# N0CT!S AI — Autonomous Incident Intelligence Command Center

**THINK. INVESTIGATE. ACT. VERIFY.**

N0CT!S AI is a hackathon prototype that demonstrates a human-supervised, multi-agent incident-response workflow. It investigates an incident description, forms a probable diagnosis, proposes a recovery plan, waits for human approval, simulates execution, and reports workflow verification.

> **Safety note:** The included execution agent is a simulation. It does not connect to or modify production infrastructure. Verification confirms completion of the demo workflow, not recovery of a live service.

## Features

- FastAPI REST API
- LangGraph multi-stage workflow
- SQLite incident history and agent-event timeline
- SQLite-backed LangGraph checkpoints
- Human approval gate before simulated execution
- Streamlit command-center dashboard
- Optional OpenAI-compatible model summary; deterministic local fallback when no API key is configured
- Basic API tests

## Architecture

`Incident input → Investigation → Diagnosis → Recovery plan → Human approval → Simulated execution → Workflow verification`

The LangGraph checkpoint pauses before the execution node. The API resumes the saved thread only after an explicit approval request.

## Requirements

- Python 3.10 or newer (Python 3.11/3.12 recommended for broad package compatibility)
- Windows, macOS, or Linux
- Optional OpenAI API key

## Windows PowerShell setup

Open PowerShell in the extracted `N0CTIS-AI` folder:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` in Notepad if you want to add an API key. The application works without one.

### Start the API

```powershell
python -m uvicorn backend.main:app --reload
```

- API health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

Keep this terminal open.

### Start the dashboard

Open a second PowerShell window, move to the extracted project folder, activate the environment, and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
streamlit run dashboard.py
```

Open the local URL Streamlit prints, normally http://localhost:8501.

## Quick API demo

Create an incident:

```powershell
$body = @{
  description = "CPU usage is 95%, response time is 850 ms, error rate is 12%, and the service dependency is intermittently unavailable."
} | ConvertTo-Json

$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/incidents -ContentType "application/json" -Body $body
$result
```

Copy the returned `thread_id`, then approve the simulated recovery:

```powershell
$thread = "PASTE_THREAD_ID_HERE"
$approval = @{ approved = $true } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/incidents/$thread/resume" -ContentType "application/json" -Body $approval
```

Read incident history:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/incidents
```

## Run tests

```powershell
pytest -q
```

## Project structure

```text
N0CTIS-AI/
├── backend/
│   ├── __init__.py
│   ├── agents.py
│   ├── config.py
│   ├── database.py
│   ├── graph.py
│   ├── llm.py
│   └── main.py
├── data/
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
├── dashboard.py
├── README.md
└── requirements.txt
```

## GitHub publishing checklist

- Keep `.env`, database files, virtual environments, and secrets out of the repository.
- Commit `.env.example`, not `.env`.
- Do not publish API keys, credentials, private logs, or real customer data.
- Replace demo claims with results from tests you actually ran.

## Current limitations and next steps

- The incident analysis is a lightweight prototype, not a production observability integration.
- The recovery actions and verification are simulated.
- The optional LLM is used only to summarize the incident text; deterministic local logic performs the structured demo analysis.
- Production deployment would require authenticated users, role-based approval, audit controls, observability integrations, secrets management, rollback design, and real health probes.
