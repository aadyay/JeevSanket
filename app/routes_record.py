"""A7 animal history and claim-ready PDF endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from . import db
from .auth import current_user, can_access_animal
from .pdf import build_claim_pdf
router=APIRouter()
@router.get('/animals/{animal_id}/history')
def animal_history(animal_id:str,user=Depends(current_user)):
    animal=db.get_animal(animal_id); can_access_animal(user,animal)
    events=db.list_events(animal_id)
    with db.connect() as c: reminders=[dict(r) for r in c.execute('SELECT * FROM reminders WHERE animal_id=? ORDER BY due_at',(animal_id,)).fetchall()]
    return {'animal':animal,'events':events,'reminders':reminders}
@router.get('/animals/{animal_id}/claim-pdf')
def claim_pdf(animal_id:str,user=Depends(current_user)):
    animal=db.get_animal(animal_id); can_access_animal(user,animal)
    try: content=build_claim_pdf(animal_id)
    except ValueError: raise HTTPException(404,'Animal not found')
    return Response(content,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="JeevSanket-{animal_id}-record.pdf"'})
