"""The UnderCover backend."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import JsonValue

from backend.store import INSTRUCTIONS, Record, Store


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    path = Path(os.getenv("UNDERCOVER_DB", "undercover.sqlite3"))
    application.state.store = Store(path)
    application.state.store.seed()
    yield


app = FastAPI(title="UnderCover", lifespan=lifespan)


def get_store(request: Request) -> Store:
    return request.app.state.store


Database = Annotated[Store, Depends(get_store)]


@app.get("/api/health", operation_id="health")
def health() -> dict[str, str]:
    """Check that the backend is running."""
    return {"status": "ok"}


@app.get("/api/claims", operation_id="list_claims")
def list_claims(db: Database) -> list[Record]:
    """List claims in the queue."""
    return db.claims()


@app.get("/api/claims/{claim_id}", operation_id="get_claim")
def get_claim(claim_id: str, db: Database) -> Record:
    """Read the claim and supporting records."""
    claim = db.claim(claim_id)
    if claim is None:
        raise HTTPException(404, "Claim not found")
    return claim


@app.get("/api/policy-wording", operation_id="get_policy_wording")
def policy_wording(db: Database) -> JsonValue:
    """Read the versioned policy wording."""
    return db.reference("wording")


@app.get("/api/agent/instructions", operation_id="get_agent_instructions")
def instructions() -> dict[str, str]:
    """Read the agent instructions."""
    return {"text": INSTRUCTIONS}


@app.get("/api/handlers", operation_id="list_handlers")
def handlers(db: Database) -> JsonValue:
    """List handlers who can sign off."""
    return db.reference("handlers")
