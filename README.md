# Mini Task/Ticket Tracker

FastAPI backend, SQLite storage, Pydantic validation and a Streamlit UI.
Requires Python 3.10 or newer.

## Install

```bash
python -m venv .venv
source .venv/bin/activate      # Git Bash: source .venv/Scripts/activate
                               # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

## Run

Use two terminals, with `.venv` activated in both.

```bash
uvicorn app.main:app --reload       # API docs: http://127.0.0.1:8000/docs
streamlit run ui/streamlit_app.py   # UI: http://localhost:8501
```

## Test

```bash
pytest -v
```

Tests use a temporary database, so `tickets.db` is not touched.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tickets` | List tickets |
| POST | `/tickets` | Create a ticket (201) |
| PATCH | `/tickets/{ticket_id}` | Update status and/or priority (404 if missing) |

Invalid input returns 422.
