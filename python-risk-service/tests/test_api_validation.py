from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_score_rejects_zero_amount():
    response = client.post("/score", json={"customerId": "C-1", "amount": 0})
    assert response.status_code == 422


def test_score_rejects_missing_amount():
    response = client.post("/score", json={"customerId": "C-1"})
    assert response.status_code == 422


def test_score_rejects_empty_customer_id():
    response = client.post("/score", json={"customerId": "", "amount": 100})
    assert response.status_code == 422


def test_score_returns_same_body_twice():
    payload = {"customerId": "C-1001", "amount": 1250}
    assert client.post("/score", json=payload).json() == client.post("/score", json=payload).json()


def test_score_echoes_correlation_id():
    response = client.post(
        "/score",
        json={"customerId": "C-1", "amount": 100},
        headers={"X-Correlation-ID": "TEST-123"},
    )
    assert response.headers["x-correlation-id"] == "TEST-123"
