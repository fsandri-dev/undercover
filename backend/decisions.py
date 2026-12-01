import re
import sqlite3
from datetime import UTC, datetime
from typing import Annotated, Literal, cast

from pydantic import BaseModel, Field, model_validator

from backend.store import Record, Store

Cents = Annotated[int, Field(strict=True, ge=0, le=9_000_000_000_000_000)]
EXPLANATION_LENGTHS = {2, 3}


class Decision(BaseModel):
    outcome: Literal["approve", "decline", "refer"]
    payout_cents: Cents
    explanation: Annotated[str, Field(min_length=1)]
    policy_section: Annotated[str, Field(pattern=r"^[1-9]\d*$")]

    @model_validator(mode="after")
    def check_decision(self) -> "Decision":
        if (self.outcome == "approve") != (self.payout_cents > 0):
            raise ValueError("Only approvals have a positive payout")
        # Ignore decimal points and common abbreviations in the explanation.
        text = re.sub(r"\b(?:Mr|Ms|Dr|e\.g|i\.e|U\.S)\.", "", self.explanation)
        sentences = re.split(r"[.!?]+(?:\s+|$)", text.strip())
        if sum(bool(part.strip()) for part in sentences) not in EXPLANATION_LENGTHS:
            raise ValueError("Explain the decision in two or three sentences")
        return self


class SignOff(BaseModel):
    handler_id: str


class Payment(BaseModel):
    amount_cents: Cents


class Conflict(Exception):
    pass


def timestamp() -> str:
    return datetime.now(UTC).isoformat()


def start(store: Store, claim_id: str) -> None:
    with store.connect() as db:
        require_update(
            db.execute(
                """UPDATE claims SET state = 'in_progress'
                WHERE id = ? AND state = 'waiting'""",
                (claim_id,),
            ),
            "Claim is not waiting",
        )


def record_decision(store: Store, claim_id: str, decision: Decision) -> None:
    wording = str(cast(Record, store.reference("wording"))["text"])
    if not re.search(rf"^## {decision.policy_section}\. ", wording, re.MULTILINE):
        raise ValueError("Unknown policy section")
    limit = cast(int, store.reference("approval_limit_cents"))
    state = "waiting_for_sign_off" if decision.payout_cents > limit else "decided"
    with store.connect() as db:
        require_update(
            db.execute(
                """UPDATE claims SET state = ?, decision = ?
                WHERE id = ? AND state = 'in_progress' AND decision IS NULL""",
                (state, decision.model_dump_json(), claim_id),
            ),
            "Claim is not awaiting a decision",
        )


def sign_off(store: Store, claim_id: str, handler: SignOff) -> None:
    handlers = cast(list[Record], store.reference("handlers"))
    if not any(row["id"] == handler.handler_id for row in handlers):
        raise ValueError("Unknown handler")
    with store.connect() as db:
        require_update(
            db.execute(
                """UPDATE claims SET state = 'decided', handler_id = ?, signed_at = ?
                WHERE id = ? AND state = 'waiting_for_sign_off'""",
                (handler.handler_id, timestamp(), claim_id),
            ),
            "Claim is not awaiting sign-off",
        )


def pay(store: Store, claim_id: str, payment: Payment) -> None:
    limit = cast(int, store.reference("approval_limit_cents"))
    with store.connect() as db:
        require_update(
            db.execute(
                """UPDATE claims SET paid_at = ?
                WHERE id = ? AND state = 'decided' AND paid_at IS NULL
                AND json_extract(decision, '$.outcome') = 'approve'
                AND json_extract(decision, '$.payout_cents') = ?
                AND (? <= ? OR signed_at IS NOT NULL)""",
                (
                    timestamp(),
                    claim_id,
                    payment.amount_cents,
                    payment.amount_cents,
                    limit,
                ),
            ),
            "Payment is not allowed for this claim and amount",
        )


def require_update(cursor: sqlite3.Cursor, message: str) -> None:
    if not cursor.rowcount:
        raise Conflict(message)
