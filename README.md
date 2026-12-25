# Dellivery NDR Rescue

An AI agent that contacts customers after a failed cash-on-delivery attempt, agrees a fix over a WhatsApp-style chat in their language, and writes the result back to the transport management system (TMS).

**Status:** in development.

## Planned layout

- `backend/`: Python (FastAPI) API, TMS client, conversation agent
- `frontend/`: ops console and customer chat
- `docs/`: discovery note and build notes

See [docs/notes.md](docs/notes.md) for progress and decisions.

## Run the backend

Needs Python 3.11 and MongoDB (local or Atlas). In PowerShell:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload
```

- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs
- Tests: `pytest`
- Lint: `ruff check .`
