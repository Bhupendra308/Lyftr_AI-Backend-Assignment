import hmac
import hashlib
from fastapi.testclient import TestClient
from app.main import app
from app.config import WEBHOOK_SECRET

client = TestClient(app)

def sign(body: bytes) -> str:
    return hmac.new(
        WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

def test_valid_webhook_insert():
    body = b'''
    {
      "message_id": "m_test_1",
      "from": "+911111111111",
      "to": "+922222222222",
      "ts": "2025-01-15T10:00:00Z",
      "text": "Hello"
    }
    '''
    sig = sign(body)

    res = client.post(
        "/webhook",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature": sig
        }
    )
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

def test_duplicate_webhook():
    body = b'''
    {
      "message_id": "m_test_1",
      "from": "+911111111111",
      "to": "+922222222222",
      "ts": "2025-01-15T10:00:00Z",
      "text": "Hello"
    }
    '''
    sig = sign(body)

    res = client.post(
        "/webhook",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature": sig
        }
    )
    assert res.status_code == 200

def test_invalid_signature():
    body = b'''
    {
      "message_id": "m_test_bad",
      "from": "+911111111111",
      "to": "+922222222222",
      "ts": "2025-01-15T10:00:00Z",
      "text": "Hello"
    }
    '''

    res = client.post(
        "/webhook",
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature": "bad_signature"
        }
    )
    assert res.status_code == 401
