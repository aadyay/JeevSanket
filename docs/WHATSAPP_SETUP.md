# JeevSanket WhatsApp Cloud API

The prototype accepts incoming WhatsApp text messages from explicitly
allowlisted sender numbers. Messages create unconfirmed draft cases using
the existing symptom extraction engine. Existing farmer confirmation
continues to control triage. This is not a diagnosis.

## Local environment

Set these values in your untracked local `.env`:

- `META_APP_SECRET`: Meta App Settings > Basic > App Secret.
- `META_VERIFY_TOKEN`: a private string you choose; enter the same value in Meta.
- `WHATSAPP_ACCESS_TOKEN`: Cloud API access token.
- `WHATSAPP_PHONE_NUMBER_ID`: test phone number ID.
- `WHATSAPP_ALLOWED_SENDERS`: permitted sender numbers, digits only,
  comma-separated, international format.
- `WHATSAPP_DEMO_FARMER_ID=U-F01`: demo farmer linked to the permitted sender.

Never commit `.env` or share these secrets in chat.

## Callback

Run `uvicorn app.main:app --reload`, expose port 8000 using an HTTPS tunnel,
and set the Meta callback URL to:

`https://YOUR-TUNNEL-HOST/webhooks/whatsapp`

Use the same verify token in Meta and subscribe to the `messages` field.
Incoming POST events are validated using Meta's `X-Hub-Signature-256`.

## Prototype limitations

- Text messages only; voice-note transcription is not implemented.
- Unknown senders are ignored.
- Duplicate Meta message IDs are ignored.
- Messages with no recognised symptom ask the sender for more details.
- Kannada script is detected, but the current extraction function does not
  yet activate Kannada phrase extraction.
- The test phone number is subject to Meta's test-recipient restrictions.
