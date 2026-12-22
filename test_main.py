from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_message_flags_otp_request():
    response = client.post("/analyze", json={"type": "message", "content": "أرسل رمز التحقق الآن"})
    assert response.status_code == 200
    body = response.json()
    assert body["demo"] is True
    assert body["score"] >= 35

def test_invalid_type_rejected():
    response = client.post("/analyze", json={"type": "video", "content": "hello"})
    assert response.status_code == 422

def test_link_without_domain_flagged():
    response = client.post("/analyze", json={"type": "link", "content": "not a url"})
    assert response.status_code == 200
    assert response.json()["score"] >= 30
