from pathlib import Path

import pytest
from fastapi.testclient import TestClient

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
