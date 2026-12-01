import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

import uvicorn
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from agent.main import run as run_agent
from backend import runs

PORT = 8010
attempted: set[str] = set()
cases = {
    "CLM-1001": ("approve", 42000),
    "CLM-1002": ("approve", 125000),
    "CLM-1003": ("decline", 0),
    "CLM-1004": ("refer", 0),
}


def run(claim_id, thread_id, *, progress):
    def replies():
        sleep(1.5)
        if claim_id == "CLM-1005" and claim_id not in attempted:
            attempted.add(claim_id)
            raise RuntimeError("Scripted failure")
        outcome, payout = cases.get(claim_id, ("refer", 0))
        yield AIMessage(
            content=json.dumps(
                {
                    "outcome": outcome,
                    "payout_cents": payout,
                    "explanation": "This is a test decision. No real payment is made.",
                    "policy_section": "3",
                }
            )
        )

    run_agent(
        claim_id,
        thread_id,
        llm=GenericFakeChatModel(messages=replies()),
        progress=progress,
    )


if __name__ == "__main__":
    runs.run = run
    with TemporaryDirectory() as directory:
        os.environ["UNDERCOVER_DB"] = str(Path(directory) / "browser.sqlite3")
        os.environ["UNDERCOVER_API_URL"] = f"http://127.0.0.1:{PORT}"
        uvicorn.run("backend.main:app", port=PORT)
