"""Kavya-owned photo/reminder/demo routes."""

from pathlib import Path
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


@router.get('/me/reminders')
def reminders(user=Depends(current_user)):
    return {'items': db.list_reminders(user['user_id'])}


@router.post('/demo/fastforward')
def fastforward(
    body: FastForwardBody,
    user=Depends(require_role('union')),
):
    if body.days < 0 or body.days > 365:
        raise HTTPException(400, 'days must be between 0 and 365')

    db.set_clock_offset(body.days)
    return mocks.fastforward(body.days)


@router.post('/demo/reset')
def reset_demo(user=Depends(require_role('union'))):
    seed.reset()
    return mocks.reset()
