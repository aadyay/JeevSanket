"""Kavya-owned photo/reminder/demo routes. Mocked safely until her implementation is merged."""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
from .auth import current_user, require_role, can_access_case
from . import mocks, db, seed
router=APIRouter()
class FastForwardBody(BaseModel): days:int=1
@router.post('/demo/seed-outbreak')
def seed_outbreak(user=Depends(require_role('union'))): return mocks.seed_outbreak()
@router.post('/cases/{case_id}/photo')
async def photo(case_id:str, file:UploadFile=File(...), user=Depends(current_user)):
    case=db.get_case(case_id); can_access_case(user,case)
    return mocks.photo(case_id)
@router.get('/me/reminders')
def reminders(user=Depends(current_user)): return {'items':db.list_reminders(user['user_id'])}
@router.post('/demo/fastforward')
def fastforward(body:FastForwardBody,user=Depends(require_role('union'))):
    if body.days<0 or body.days>365: raise HTTPException(400,'days must be between 0 and 365')
    db.set_clock_offset(body.days)
    return mocks.fastforward(body.days)
@router.post('/demo/reset')
def reset_demo(user=Depends(require_role('union'))): seed.reset(); return mocks.reset()
