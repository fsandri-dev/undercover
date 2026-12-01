"""The UnderCover backend."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import JsonValue

from backend.decisions import (
    Conflict,
    Decision,
    Payment,
    SignOff,
    pay,
    record_decision,
    sign_off,
    start,
    timestamp,
)
from backend.runs import activity, event, execute
from backend.store import INSTRUCTIONS, Record, Store


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    path = Path(os.getenv("UNDERCOVER_DB", "undercover.sqlite3"))
    application.state.store = Store(path)
    application.state.store.seed()
    with application.state.store.connect() as db:
        db.execute(
            """INSERT INTO activity (claim_id, timestamp, message)
            SELECT id, ?, 'Run interrupted. Run the agent again.'
            FROM claims WHERE state = 'in_progress'""",
            (timestamp(),),
        )
        db.execute("UPDATE claims SET state = 'waiting' WHERE state = 'in_progress'")
    yield


app = FastAPI(title="UnderCover", lifespan=lifespan)


@app.exception_handler(Conflict)
def handle_conflict(_request: Request, error: Conflict) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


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


@app.post(
    "/api/claims/{claim_id}/decision", operation_id="record_decision", status_code=204
)
def decide(claim_id: str, decision: Decision, db: Database) -> Response:
    """Record a decision and its policy citation."""
    get_claim(claim_id, db)
    try:
        record_decision(db, claim_id, decision)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    return Response(status_code=204)


@app.post("/api/claims/{claim_id}/sign-off", operation_id="sign_off", status_code=204)
def approve_payment(claim_id: str, handler: SignOff, db: Database) -> Response:
    """Record a handler's sign-off for a large payout."""
    get_claim(claim_id, db)
    try:
        sign_off(db, claim_id, handler)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    event(db, claim_id, "Handler signed off")
    return Response(status_code=204)


@app.post(
    "/api/claims/{claim_id}/payment", operation_id="simulate_payment", status_code=204
)
def simulate_payment(claim_id: str, payment: Payment, db: Database) -> Response:
    """Simulate payment of the exact approved amount."""
    get_claim(claim_id, db)
    pay(db, claim_id, payment)
    event(db, claim_id, "Payment simulated")
    return Response(status_code=204)


@app.post("/api/claims/{claim_id}/run", operation_id="start_claim_run", status_code=202)
def run_claim(claim_id: str, tasks: BackgroundTasks, db: Database) -> dict[str, str]:
    """Start an agent run for a waiting claim."""
    get_claim(claim_id, db)
    start(db, claim_id)
    run_id = str(uuid4())
    event(db, claim_id, "Agent started")
    tasks.add_task(execute, db, claim_id, run_id)
    return {"run_id": run_id, "state": "in_progress"}


@app.get("/api/claims/{claim_id}/activity", operation_id="list_claim_activity")
def claim_activity(claim_id: str, db: Database) -> list[Record]:
    """List claim milestones in order."""
    get_claim(claim_id, db)
    return activity(db, claim_id)
