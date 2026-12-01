from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.decisions import start
from backend.main import app
from backend.store import Store


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("UNDERCOVER_DB", str(tmp_path / "pilot.sqlite3"))
    with TestClient(app) as session:
        yield session


def test_seed_and_detail(client):
    first = client.get("/api/claims").json()
    assert len({row["id"] for row in first}) == len(first) == 25
    assert {row["state"] for row in first} == {"waiting"}
    Store(app.state.store.path).seed()
    assert client.get("/api/claims").json() == first
    detail = client.get("/api/claims/CLM-1001").json()
    assert detail["claim"]["items"][0]["amount"] == 24500
    assert detail["claim"]["story"]
    assert detail["claim"]["documents"]
    assert detail["customer"]["previous_claims"]
    assert detail["policy"]["policy_id"] == "POL-2001"
    assert detail["plan"]["plan"] == "premium"
    assert detail["add_ons"] == []
    assert client.get("/api/claims/missing").status_code == 404


def test_reference_and_openapi(client):
    assert client.get("/api/policy-wording").json()["version"] == "2026.1"
    assert "UnderCover Agent" in client.get("/api/agent/instructions").json()["text"]
    assert client.put("/api/agent/instructions").status_code == 405
    assert len(client.get("/api/handlers").json()) == 3
    operations = [
        operation
        for path in client.get("/openapi.json").json()["paths"].values()
        for operation in path.values()
    ]
    assert len({op["operationId"] for op in operations}) == len(operations)
    assert all("\n" not in op["description"] and op["description"] for op in operations)
    assert all(p["required"] for op in operations for p in op.get("parameters", []))


def test_only_allowlisted_data_is_read(monkeypatch, tmp_path):
    reads = set()
    read = Path.read_text

    def tracked(path, *args, **kwargs):
        reads.add(path.name)
        return read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", tracked)
    Store(tmp_path / "pilot.sqlite3").seed()
    assert reads == {
        "claims.json",
        "company.json",
        "customers.json",
        "handlers.json",
        "plans.json",
        "policies.json",
        "policy_wording.md",
    }


@pytest.mark.parametrize(
    "path", ["/data/evals/decisions.json", "/data/claims_manual.md"]
)
def test_private_files_are_not_served(client, path):
    assert client.get(path).status_code == 404


@pytest.fixture
def working(client):
    claim_id = "CLM-1001"
    start(app.state.store, claim_id)
    return f"/api/claims/{claim_id}"


def decision(outcome="approve", amount=100000):
    return {
        "outcome": outcome,
        "payout_cents": amount,
        "policy_section": "3",
        "explanation": "The carrier confirmed the delay. Receipts support the cost.",
    }


@pytest.mark.parametrize(
    ("amount", "state"), [(100000, "decided"), (100001, "waiting_for_sign_off")]
)
def test_payment_boundary(client, working, amount, state):
    payment = {"amount_cents": amount}
    handler = {"handler_id": "HND-01"}
    assert (
        client.post(working + "/decision", json=decision(amount=amount)).status_code
        == 204
    )
    assert client.get(working).json()["state"] == state
    if amount > 100000:
        assert client.post(working + "/payment", json=payment).status_code == 409
        assert client.get(working).json()["paid_at"] is None
        assert (
            client.post(working + "/sign-off", json={"handler_id": "bad"}).status_code
            == 422
        )
        assert client.post(working + "/sign-off", json=handler).status_code == 204
        assert client.get(working).json()["paid_at"] is None
    assert client.post(working + "/sign-off", json=handler).status_code == 409
    assert (
        client.post(working + "/payment", json={"amount_cents": amount + 1}).status_code
        == 409
    )
    assert client.post(working + "/payment", json=payment).status_code == 204
    assert client.post(working + "/payment", json=payment).status_code == 409
    reopened = Store(app.state.store.path)
    reopened.seed()
    detail = reopened.claim("CLM-1001")
    assert detail == client.get(working).json()
    assert detail is not None
    assert detail["state"] == "decided"
    assert detail["paid_at"]
    if amount > 100000:
        assert detail["signed_at"]
        assert detail["handler_id"] == "HND-01"


@pytest.mark.parametrize("outcome", ["decline", "refer"])
def test_nonapproval_cannot_pay(client, working, outcome):
    assert client.post(working + "/decision", json=decision(outcome)).status_code == 422
    assert (
        client.post(working + "/decision", json=decision(outcome, 0)).status_code == 204
    )
    assert client.get(working).json()["state"] == "decided"
    assert (
        client.post(working + "/payment", json={"amount_cents": 0}).status_code == 409
    )


@pytest.mark.parametrize(
    "change",
    [
        {"explanation": ""},
        {"explanation": "One sentence."},
        {"policy_section": "99"},
        {"payout_cents": 0},
    ],
)
def test_invalid_decision_keeps_state(client, working, change):
    assert (
        client.post(working + "/decision", json=decision() | change).status_code == 422
    )
    assert client.get(working).json()["state"] == "in_progress"


def test_racing_decisions_and_payments(client, working):
    with ThreadPoolExecutor(2) as pool:
        for action, payload in (
            ("decision", decision()),
            ("payment", {"amount_cents": 100000}),
        ):
            requests = [
                pool.submit(client.post, working + "/" + action, json=payload)
                for _ in range(2)
            ]
            assert sorted(result.result().status_code for result in requests) == [
                204,
                409,
            ]
