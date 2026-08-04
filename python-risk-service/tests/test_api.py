from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_score_endpoint():
    response = client.post("/score", json={"customerId": "C-1001", "amount": 1250})
    assert response.status_code == 200
    body = response.json()
    assert "riskScore" in body
    assert body["riskLevel"] in {"LOW", "MEDIUM", "HIGH"}


def test_invalid_amount_returns_422():
    response = client.post("/score", json={"customerId": "C-1001", "amount": 0})
    assert response.status_code == 422
