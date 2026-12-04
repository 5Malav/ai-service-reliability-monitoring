from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_ask_success_returns_request_id() -> None:
    response = client.post("/ask", json={"question": "Generate a sales report"})
    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "success"
    assert "35,850.00" in body["response"]
    assert body["request_id"] == response.headers["X-Request-ID"]


def test_empty_question_returns_422_with_request_id() -> None:
    response = client.post("/ask", json={"question": ""}, headers={"X-Request-ID": "test-422"})
    assert response.status_code == 422
    assert response.json()["request_id"] == "test-422"


def test_unsupported_question_returns_400() -> None:
    response = client.post("/ask", json={"question": "What is the weather?"})
    assert response.status_code == 400
    assert response.json()["error"]["type"] == "unsupported_question"


def test_sales_outage_returns_503(monkeypatch) -> None:
    monkeypatch.setenv("SIMULATE_SALES_OUTAGE", "true")
    response = client.post("/ask", json={"question": "What are the total sales?"})
    assert response.status_code == 503


def test_metrics_counts_ask_requests() -> None:
    client.post("/ask", json={"question": "What are the total sales?"})
    response = client.get("/metrics")
    assert response.status_code == 200
    assert 'endpoint="/ask"' in response.text