import hashlib
import hmac
import json
import os
import uuid

os.environ.setdefault("APP_SECRET", "test-only-secret-not-for-deployment")

from fastapi.testclient import TestClient
from app import db
from app.main import app


def signed(payload):
    raw = json.dumps(payload, separators=(",", ":")).encode()
    digest = hmac.new(
        b"test-meta-secret", raw, hashlib.sha256
    ).hexdigest()
    return raw, "sha256=" + digest


def payload(sender="919999999999", mid="wamid.test.001", text="cow is not eating"):
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "field": "messages",
                "value": {
                    "metadata": {"phone_number_id": "test-phone-id"},
                    "messages": [{
                        "from": sender,
                        "id": mid,
                        "type": "text",
                        "text": {"body": text},
                    }],
                },
            }],
        }],
    }


def test_whatsapp_verify_challenge(monkeypatch):
    monkeypatch.setenv("META_VERIFY_TOKEN", "verify-test")
    with TestClient(app) as client:
        response = client.get(
            "/webhooks/whatsapp",
            params={
                "hub.mode": "subscribe",
                "hub.verify_token": "verify-test",
                "hub.challenge": "challenge-123",
            },
        )
    assert response.status_code == 200
    assert response.text == "challenge-123"


def test_whatsapp_rejects_invalid_signature(monkeypatch):
    monkeypatch.setenv("META_APP_SECRET", "test-meta-secret")
    raw, _ = signed(payload())
    with TestClient(app) as client:
        response = client.post(
            "/webhooks/whatsapp",
            content=raw,
            headers={"X-Hub-Signature-256": "sha256=invalid"},
        )
    assert response.status_code == 403


def test_whatsapp_creates_draft_once(monkeypatch):
    monkeypatch.setenv("META_APP_SECRET", "test-meta-secret")
    monkeypatch.setenv("WHATSAPP_ALLOWED_SENDERS", "919999999999")
    monkeypatch.setenv("WHATSAPP_DEMO_FARMER_ID", "U-F01")
    monkeypatch.setenv("WHATSAPP_PHONE_NUMBER_ID", "test-phone-id")
    message_id = f"wamid.draft.{uuid.uuid4().hex}"
    raw, signature = signed(payload(mid=message_id))
    headers = {"X-Hub-Signature-256": signature}

    with TestClient(app) as client:
        first = client.post("/webhooks/whatsapp", content=raw, headers=headers)
        second = client.post("/webhooks/whatsapp", content=raw, headers=headers)

    assert first.status_code == 200, first.text
    assert first.json()["processed"] == 1
    assert second.status_code == 200
    assert second.json()["processed"] == 0

    with db.connect() as conn:
        row = conn.execute(
            "SELECT case_id FROM whatsapp_messages WHERE message_id=?",
            (message_id,),
        ).fetchone()
    assert row and row["case_id"]
    case = db.get_case(row["case_id"])
    assert case["status"] == "draft"
    assert case["confirmed"] is False
    assert "not_eating" in case["symptoms"]


def test_whatsapp_ignores_unknown_sender(monkeypatch):
    monkeypatch.setenv("META_APP_SECRET", "test-meta-secret")
    monkeypatch.setenv("WHATSAPP_ALLOWED_SENDERS", "918888888888")
    monkeypatch.setenv("WHATSAPP_PHONE_NUMBER_ID", "test-phone-id")
    raw, signature = signed(payload(mid="wamid.unknown.test"))

    with TestClient(app) as client:
        response = client.post(
            "/webhooks/whatsapp",
            content=raw,
            headers={"X-Hub-Signature-256": signature},
        )

    assert response.status_code == 200
    assert response.json()["processed"] == 0


def test_whatsapp_greeting_does_not_create_case(monkeypatch):
    monkeypatch.setenv("META_APP_SECRET", "test-meta-secret")
    monkeypatch.setenv("WHATSAPP_ALLOWED_SENDERS", "919999999999")
    monkeypatch.setenv("WHATSAPP_PHONE_NUMBER_ID", "test-phone-id")
    message_id = f"wamid.hello.{uuid.uuid4().hex}"
    raw, signature = signed(payload(mid=message_id, text="hello"))

    with TestClient(app) as client:
        response = client.post(
            "/webhooks/whatsapp",
            content=raw,
            headers={"X-Hub-Signature-256": signature},
        )

    assert response.status_code == 200
    assert response.json()["processed"] == 1
    with db.connect() as conn:
        row = conn.execute(
            "SELECT case_id,status FROM whatsapp_messages WHERE message_id=?",
            (message_id,),
        ).fetchone()
    assert row and row["case_id"] is None
    assert row["status"] == "needs_symptoms"
