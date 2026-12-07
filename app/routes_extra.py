"""Kavya-owned photo/reminder/demo routes."""
from fastapi.responses import FileResponse
from pathlib import Path
from datetime import datetime, timedelta
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel

from .auth import current_user, require_role, can_access_case
from . import mocks, db, seed

router = APIRouter()

UPLOAD_DIR = Path("uploads")
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
MAX_PHOTO_BYTES = 5 * 1024 * 1024


class FastForwardBody(BaseModel):
    days: int = 1


@router.post('/demo/seed-outbreak')
def seed_outbreak(user=Depends(require_role('union'))):
    return mocks.seed_outbreak()


@router.post('/cases/{case_id}/photo')
async def photo(
    case_id: str,
    file: UploadFile = File(...),
    user=Depends(current_user),
):
    case = db.get_case(case_id)

    if not case:
        raise HTTPException(404, 'Case not found')

    can_access_case(user, case)

    extension = ALLOWED_IMAGE_TYPES.get(file.content_type)
    if not extension:
        raise HTTPException(400, 'Only JPEG, PNG, and WebP images are allowed')

    data = await file.read()

    if not data:
        raise HTTPException(400, 'Uploaded photo is empty')

    if len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(400, 'Photo must be 5 MB or smaller')

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{case_id}-{uuid.uuid4().hex[:10]}{extension}"
    path = UPLOAD_DIR / filename
    path.write_bytes(data)

    event = db.add_event(
        animal_id=case['animal_id'],
        case_id=case_id,
        event_type='photo',
        detail='Photo uploaded',
        photo_path=str(path),
    )

    return {
        'case_id': case_id,
        'photo_path': str(path),
        'status': 'uploaded',
        'event_id': event['event_id'],
    }

@router.get('/cases/{case_id}/photo')
def get_case_photo(case_id: str, user=Depends(current_user)):
    case = db.get_case(case_id)

    if not case:
        raise HTTPException(404, 'Case not found')

    can_access_case(user, case)

    events = db.list_events(case['animal_id'])

    photos = [
        event for event in events
        if event.get('case_id') == case_id
        and event.get('type') == 'photo'
        and event.get('photo_path')
    ]

    if not photos:
        raise HTTPException(404, 'No photo uploaded for this case')

    upload_root = UPLOAD_DIR.resolve()
    photo_path = Path(photos[-1]['photo_path']).resolve()

    if not photo_path.is_relative_to(upload_root):
        raise HTTPException(403, 'Invalid photo location')

    if not photo_path.is_file():
        raise HTTPException(404, 'Photo file not found')

    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
    }.get(photo_path.suffix.lower(), 'application/octet-stream')

    return FileResponse(photo_path, media_type=media_type)
@router.get('/me/reminders')
def reminders(user=Depends(current_user)):
    return {'items': db.list_reminders(user['user_id'])}


def _ensure_followup_reminders():
    """Create one follow-up reminder for each completed visit."""
    created = 0

    for case in db.list_cases():
        events = db.list_events(case['animal_id'])

        for event in events:
            if event['case_id'] != case['case_id']:
                continue

            if event['type'] != 'visit_done':
                continue

            existing = [
                reminder
                for reminder in db.list_reminders(
                    db.get_animal(case['animal_id'])['owner_user_id']
                )
                if reminder['animal_id'] == case['animal_id']
                and reminder['kind'] == 'followup'
            ]

            if existing:
                continue

            visited_at = datetime.fromisoformat(
                event['created_at'].replace('Z', '+00:00')
            )
            due_at = visited_at + timedelta(days=1)

            db.create_reminder(
                animal_id=case['animal_id'],
                kind='followup',
                due_at=due_at.isoformat(),
                status='due',
            )
            created += 1

    return created


def _send_due_reminders():
    """Notify owners about due follow-up reminders exactly once."""
    sent = 0
    current_time = datetime.fromisoformat(
        db.now().replace('Z', '+00:00')
    )

    for animal in db.list_animals():
        owner_id = animal['owner_user_id']

        for reminder in db.list_reminders(owner_id):
            if reminder['status'] != 'due':
                continue

            due_at = datetime.fromisoformat(
                reminder['due_at'].replace('Z', '+00:00')
            )

            if due_at > current_time:
                continue

            message = (
                f"Follow-up reminder for {animal['nickname']}. "
                "Please check the animal and report any changes. "
                "This is guidance, not a diagnosis."
            )

            case_id = None
            for event in db.list_events(animal['animal_id']):
                if event['type'] == 'visit_done':
                    case_id = event['case_id']
                    break

            db.create_notification(
                to_user_id=owner_id,
                case_id=case_id,
                message=message,
                channel='in_app',
            )

            with db.connect() as c:
                c.execute(
                    'UPDATE reminders SET status=? WHERE reminder_id=?',
                    ('sent', reminder['reminder_id']),
                )

            sent += 1

    return sent


@router.post('/demo/fastforward')
def fastforward(
    body: FastForwardBody,
    user=Depends(require_role('union')),
):
    if body.days < 0 or body.days > 365:
        raise HTTPException(400, 'days must be between 0 and 365')

    db.set_clock_offset(body.days)

    followups_created = _ensure_followup_reminders()
    notifications_sent = _send_due_reminders()

    return {
        'days_advanced': body.days,
        'followups_created': followups_created,
        'notifications_sent': notifications_sent,
        'message': 'Demo clock advanced. This is guidance, not a diagnosis.',
    }


@router.post('/demo/reset')
def reset_demo(user=Depends(require_role('union'))):
    seed.reset()
    return mocks.reset()
