"""FastAPI entrypoint for the Mini Ticket Tracker starter repo."""

from datetime import datetime, timezone
from contextlib import asynccontextmanager
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status

from app import db
from app.schemas import TicketCreate, TicketOut, TicketUpdate

# Must run before os.getenv() reads DB_PATH.
load_dotenv()

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    """Create a FastAPI app configured with the given SQLite database path (isolated for pytest)."""
    resolved_db = db_path or DEFAULT_DB_PATH
    if db_path is not None:
        db.init_db(resolved_db)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield

    application = FastAPI(title="Mini Ticket Tracker API", version="0.1.0", lifespan=lifespan)
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        """Report that the API is running."""
        return {"status": "ok"}

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets() -> list[dict]:
        """List all tickets, newest first."""
        return db.list_tickets(application.state.db_path)

    @application.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
    def post_ticket(payload: TicketCreate) -> dict:
        """Create a ticket."""
        created_at = datetime.now(timezone.utc).isoformat()
        if not payload.title.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Title cannot be blank whitespace.",
            )
        return db.create_ticket(
            application.state.db_path,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
        )

    @application.patch("/tickets/{ticket_id}", response_model=TicketOut)
    def patch_ticket(ticket_id: int, payload: TicketUpdate) -> dict:
        """Update a ticket's status and/or priority."""
        updated = db.update_ticket(
            application.state.db_path, ticket_id, payload.status, payload.priority
        )
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        return updated

    return application


app = create_app()
