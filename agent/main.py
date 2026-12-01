"""The UnderCover Agent."""

import json
import os
from collections.abc import Callable

import httpx
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

load_dotenv()

BACKEND_URL = "http://localhost:8000"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-6-luna"


def backend() -> httpx.Client:
    """Return a client for the UnderCover backend."""
    return httpx.Client(
        base_url=os.getenv("UNDERCOVER_API_URL", BACKEND_URL), timeout=10
    )


def read(client: httpx.Client, path: str) -> dict:
    return client.get(path).raise_for_status().json()


def model() -> ChatOpenAI:
    """Return the model named in MODEL_NAME, or GPT-6 Luna by default."""
    name = os.getenv("MODEL_NAME")
    return ChatOpenAI(
        model=name or DEFAULT_MODEL,
        base_url=OPENROUTER_BASE_URL,
        api_key=SecretStr(os.environ["OPENROUTER_API_KEY"]),
        reasoning_effort=None if name else "low",
        timeout=60,
    )


def ignore_stage(_stage: str) -> None:
    pass


def run(
    claim_id: str,
    thread_id: str,
    *,
    llm: BaseChatModel | None = None,
    progress: Callable[[str], None] = ignore_stage,
) -> None:
    """Run the agent on one assigned claim through the backend API."""
    path = f"/api/claims/{claim_id}"
    with backend() as client:
        detail = read(client, path)
        detail["customer"] = {
            "previous_claims": detail["customer"]["previous_claims"],
        }
        progress("Claim loaded")
        wording = read(client, "/api/policy-wording")
        instructions = read(client, "/api/agent/instructions")["text"]
        progress("Policy wording loaded")
        graph = create_agent(llm or model(), tools=[], system_prompt=instructions)
        prompt = json.dumps({"policy_wording": wording, "claim_evidence": detail})
        result = graph.invoke(
            {"messages": [{"role": "user", "content": prompt}]},
            config={"configurable": {"thread_id": thread_id}},
        )
        decision = json.loads(result["messages"][-1].text)
        client.post(f"{path}/decision", json=decision).raise_for_status()
        progress("Decision recorded")
        if decision["outcome"] == "approve":
            if read(client, path)["state"] == "waiting_for_sign_off":
                progress("Handler sign-off needed")
            else:
                payment = {"amount_cents": decision["payout_cents"]}
                client.post(f"{path}/payment", json=payment).raise_for_status()
