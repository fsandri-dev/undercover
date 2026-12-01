import logging
from functools import partial

from agent.main import run
from backend.decisions import timestamp
from backend.store import Record, Store

logger = logging.getLogger(__name__)


def event(store: Store, claim_id: str, message: str) -> None:
    with store.connect() as db:
        db.execute(
            "INSERT INTO activity (claim_id, timestamp, message) VALUES (?, ?, ?)",
            (claim_id, timestamp(), message),
        )


def activity(store: Store, claim_id: str) -> list[Record]:
    with store.connect() as db:
        return [
            dict(row)
            for row in db.execute(
                """SELECT id, timestamp, message FROM activity
                WHERE claim_id = ? ORDER BY id""",
                (claim_id,),
            )
        ]


def execute(store: Store, claim_id: str, thread_id: str) -> None:
    progress = partial(event, store, claim_id)
    try:
        run(claim_id, thread_id, progress=progress)
    except Exception as error:  # noqa: BLE001
        logger.warning("Claim run %s failed (%s)", thread_id, type(error).__name__)
        with store.connect() as db:
            reset = db.execute(
                """UPDATE claims SET state = 'waiting'
                WHERE id = ? AND state = 'in_progress' AND decision IS NULL""",
                (claim_id,),
            ).rowcount
            message = (
                "Agent run failed. Run the agent again."
                if reset
                else "Decision saved. If payment is pending, retry it separately."
            )
            db.execute(
                "INSERT INTO activity (claim_id, timestamp, message) VALUES (?, ?, ?)",
                (claim_id, timestamp(), message),
            )
