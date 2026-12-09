"""Secure Meta WhatsApp Cloud API webhook for prototype farmer intake."""
import hashlib
import hmac
import json
import os
import re
import uuid

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import PlainTextResponse

from . import db, extract

router = APIRouter(tags=["whatsapp"])


def setting(name, default=""):
    return os.getenv(name, default).strip()


def normalise_phone(value):
    return re.sub(r"\D", "", value or "")


def init_schema():
    with db.connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS whatsapp_messages (
                message_id TEXT PRIMARY KEY,
                sender TEXT NOT NULL,
                case_id TEXT,
                status TEXT NOT NULL,
                received_at TEXT NOT NULL
            )
        """)


def verify_signature(raw, signature):
    secret = setting("META_APP_SECRET")
    if not secret or not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(
        secret.encode(), raw, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature[7:])


def detect_language(text):
    if any("\u0900" <= c <= "\u097f" for c in text):
        return "hi"
    if any("\u0c80" <= c <= "\u0cff" for c in text):
        return "kn"
    return "en"


async def send_text(to, body):
    token = setting("WHATSAPP_ACCESS_TOKEN")
    phone_id = setting("WHATSAPP_PHONE_NUMBER_ID")
    version = setting("WHATSAPP_GRAPH_API_VERSION", "v27.0")
    if not token or not phone_id:
        return False

    url = f"https://graph.facebook.com/{version}/{phone_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"preview_url": False, "body": body},
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json=payload,
            )
            if response.is_success:
                print(f"[WhatsApp] Outbound message accepted: HTTP {response.status_code}")
                return True
            print(f"[WhatsApp] Outbound failed: HTTP {response.status_code} - {response.text[:500]}")
            return False
    except httpx.HTTPError as exc:
        print(f"[WhatsApp] Outbound request error: {type(exc).__name__}")
        return False


def create_draft(sender, message_id, text, language):
    farmer_id = setting("WHATSAPP_DEMO_FARMER_ID", "U-F01")
    farmer = db.get_user(farmer_id)
    if not farmer or farmer.get("role") != "farmer":
        raise ValueError("Configured demo farmer is not valid")

    found = extract.extract_symptoms(text, language)
    case_id = "CASE-" + uuid.uuid4().hex[:8].upper()
    animal_id = "TMP-" + uuid.uuid4().hex[:8].upper()

    with db.connect() as conn:
        old = conn.execute(
            "SELECT case_id FROM whatsapp_messages WHERE message_id=?",
            (message_id,),
        ).fetchone()
        if old:
            return old["case_id"] or "", False

        # Greetings and unrecognised messages must not become livestock cases.
        if not found["symptoms"] and not found["modifiers"]:
            conn.execute(
                "INSERT INTO whatsapp_messages VALUES(?,?,?,?,?)",
                (message_id, sender, None, "needs_symptoms", db.now()),
            )
            return "", True

        conn.execute(
            "INSERT INTO animals VALUES(?,?,?,?,?,?,?)",
            (
                animal_id, "temporary", "WhatsApp report animal", "cow",
                farmer["user_id"], farmer["village_id"], db.now(),
            ),
        )
        conn.execute(
            "INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                case_id, animal_id, farmer["village_id"],
                json.dumps(found["symptoms"], ensure_ascii=False),
                json.dumps(found["modifiers"], ensure_ascii=False),
                found["confidence"], 0, None, None, "[]", "",
                "draft", text, db.now(),
            ),
        )
        conn.execute(
            "INSERT INTO whatsapp_messages VALUES(?,?,?,?,?)",
            (message_id, sender, case_id, "received", db.now()),
        )
    return case_id, True


@router.get("/webhooks/whatsapp", response_class=PlainTextResponse)
async def verify_webhook(request: Request):
    q = request.query_params
    expected = setting("META_VERIFY_TOKEN")
    token = q.get("hub.verify_token", "")
    if (
        q.get("hub.mode") == "subscribe"
        and expected
        and token
        and hmac.compare_digest(token, expected)
        and q.get("hub.challenge")
    ):
        return PlainTextResponse(q["hub.challenge"])
    raise HTTPException(403, "Webhook verification failed")


@router.post("/webhooks/whatsapp")
async def receive_webhook(request: Request):
    raw = await request.body()
    if not verify_signature(raw, request.headers.get("X-Hub-Signature-256")):
        raise HTTPException(403, "Invalid webhook signature")

    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(400, "Invalid JSON")

    if payload.get("object") != "whatsapp_business_account":
        return {"status": "ignored"}

    allowed = {
        normalise_phone(x)
        for x in setting("WHATSAPP_ALLOWED_SENDERS").split(",")
        if normalise_phone(x)
    }
    configured_phone_id = setting("WHATSAPP_PHONE_NUMBER_ID")
    processed = 0

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            if change.get("field") != "messages":
                continue
            value = change.get("value") or {}
            metadata = value.get("metadata") or {}
            incoming_phone_id = str(metadata.get("phone_number_id", ""))
            messages = value.get("messages", [])
            print(
                f"[WhatsApp] Event: field=messages, "
                f"phone_id_match={incoming_phone_id == configured_phone_id}, "
                f"messages={len(messages)}"
            )
            if configured_phone_id and incoming_phone_id != configured_phone_id:
                print("[WhatsApp] Ignored: phone number ID mismatch")
                continue

            for message in messages:
                sender = normalise_phone(message.get("from", ""))
                message_id = str(message.get("id") or "")
                sender_allowed = sender in allowed
                print(
                    f"[WhatsApp] Incoming: sender_suffix={sender[-4:]}, "
                    f"allowed={sender_allowed}, type={message.get('type')}"
                )
                if not sender or not message_id or not sender_allowed:
                    print("[WhatsApp] Ignored: missing ID or sender not allowed")
                    continue

                with db.connect() as conn:
                    duplicate = conn.execute(
                        "SELECT 1 FROM whatsapp_messages WHERE message_id=?",
                        (message_id,),
                    ).fetchone()
                if duplicate:
                    print("[WhatsApp] Ignored: duplicate message")
                    continue

                if message.get("type") != "text":
                    await send_text(
                        sender,
                        "Please send your livestock health report as text for now. "
                        "Voice-note transcription is not enabled yet.",
                    )
                    continue

                body = str((message.get("text") or {}).get("body") or "").strip()
                if not body:
                    continue

                language = detect_language(body)
                try:
                    case_id, inserted = create_draft(
                        sender, message_id, body, language
                    )
                except ValueError as exc:
                    print(f"[WhatsApp] Draft creation failed: {exc}")
                    continue

                if not inserted:
                    continue
                processed += 1

                if case_id:
                    reply = (
                        f"Your report has been saved as draft case {case_id}. "
                        "Please open JeevSanket to review and confirm the symptoms. "
                        "Urgent concerns need assessment by a veterinary professional. "
                        "This is guidance, not a diagnosis."
                    )
                else:
                    reply = (
                        "Please describe what is wrong with your animal, "
                        "for example: not eating, fever, coughing, or reduced milk."
                    )
                await send_text(sender, reply)

    return {"status": "ok", "processed": processed}
