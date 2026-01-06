import pytest
from fastapi.testclient import TestClient

from wae.api import app


@pytest.fixture()
def client():
    with TestClient(app) as client:
        yield client


def test_submit_event(client):
    r = client.post("/events", json={"event_type": "invoice.created", "payload": {"amount": 1200, "vendor": "Acme"}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert "output_event" in body

    r2 = client.get("/executions", params={"limit": 5})
    assert r2.status_code == 200, r2.text
    rows = r2.json()
    assert len(rows) >= 1
