"""Aadya-owned core API: login, intake, confirmation, case actions and notifications."""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from . import db, extract, rules, auth, config
from .routing import order_queue
from .auth import current_user, require_role, can_access_case, can_access_animal
router=APIRouter()
class LoginBody(BaseModel): username:str|None=None; phone:str|None=None; password:str
class IntakeBody(BaseModel): text:str=''; animal_id:str|None=None; village_id:str|None=None; language:str='en'
class ConfirmBody(BaseModel): symptoms:list[str]; modifiers:list[str]=[]
class AnimalBody(BaseModel): nickname:str; species:str='cow'; village_id:str
class LinkTagBody(BaseModel): tag_id:str
class FamilyConfirmBody(BaseModel): visited:bool

def _new_id(prefix): return prefix+'-'+uuid.uuid4().hex[:8].upper()
def _paravet_for(village_id):
    for p in db.list_users('paravet'):
        if village_id in db.list_paravet_villages(p['user_id']): return p
    return None
@router.post('/login')
def login(body:LoginBody):
    user=db.get_user_by_login(body.username or body.phone or '')
    from .passwords import verify_password
    if not user or not verify_password(body.password, user['password_hash']): raise HTTPException(401,'Incorrect username/phone or password')
    return {'access_token':auth.create_token(user),'token_type':'bearer','user':{'user_id':user['user_id'],'role':user['role'],'name':user['name'],'village_id':user['village_id']}}
@router.get('/me')
def me(user=Depends(current_user)): return {k:user[k] for k in ('user_id','role','name','village_id')}
@router.get('/villages')
def villages(user=Depends(current_user)): return {'items':db.list_villages()}
@router.post('/animals')
def create_animal(body:AnimalBody,user=Depends(require_role('farmer'))):
    if body.species not in ('cow','buffalo'): raise HTTPException(400,'species must be cow or buffalo')
    village=body.village_id or user['village_id']
    if village!=user['village_id']: raise HTTPException(403,'Farmers can create animals only in their own village')
    aid='TMP-'+uuid.uuid4().hex[:8].upper()
    with db.connect() as c: c.execute('INSERT INTO animals VALUES(?,?,?,?,?,?,?)',(aid,'temporary',body.nickname,body.species,user['user_id'],village,db.now()))
    return {'animal':db.get_animal(aid),'warning':'No ear tag is linked. A missing physical tag can block an insurance claim.'}
@router.get('/animals/{animal_id}')
def get_animal(animal_id,user=Depends(current_user)):
    animal=db.get_animal(animal_id); can_access_animal(user,animal); return animal
@router.get('/animals')
def get_animals(user=Depends(require_role('farmer'))):
    animals = db.list_animals()
    return [
        animal for animal in animals
        if animal['owner_user_id'] == user['user_id']
    ]
@router.post('/animals/{animal_id}/link-tag')
def link_tag(animal_id:str,body:LinkTagBody,user=Depends(current_user)):
    animal=db.get_animal(animal_id); can_access_animal(user,animal)
    if animal['id_type']!='temporary': raise HTTPException(409,'Only a temporary animal ID can be linked to a tag')
    if not body.tag_id.strip(): raise HTTPException(400,'tag_id is required')
    with db.connect() as c: c.execute('UPDATE animals SET animal_id=?,id_type=? WHERE animal_id=?',(body.tag_id.strip(),'tag',animal_id))
    return db.get_animal(body.tag_id.strip())
@router.post('/intake')
def intake(body:IntakeBody,user=Depends(require_role('farmer'))):
    village_id=body.village_id or user['village_id']
    if village_id!=user['village_id']: raise HTTPException(403,'Farmer can report only in their own village')
    if body.animal_id:
        animal=db.get_animal(body.animal_id); can_access_animal(user,animal)
    else:
        # Create a temporary animal when no tag/animal was selected.
        aid='TMP-'+uuid.uuid4().hex[:8].upper()
        with db.connect() as c: c.execute('INSERT INTO animals VALUES(?,?,?,?,?,?,?)',(aid,'temporary','Unregistered animal','cow',user['user_id'],village_id,db.now()))
        body.animal_id=aid
    found=extract.extract_symptoms(body.text,body.language)
    cid=_new_id('CASE')
    with db.connect() as c: c.execute('INSERT INTO cases VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(cid,body.animal_id,village_id,__import__('json').dumps(found['symptoms']),__import__('json').dumps(found['modifiers']),found['confidence'],0,None,None,'[]','', 'draft',body.text,db.now()))
    return {'case_id':cid,'symptoms':found['symptoms'],'heard_text':body.text,'modifiers':found['modifiers'],'confidence':found['confidence'],'confirmed':False}
@router.post('/cases/{case_id}/confirm')
def confirm(case_id:str,body:ConfirmBody,user=Depends(require_role('farmer'))):
    case=db.get_case(case_id); can_access_case(user,case)
    if case['confirmed'] or case['status']!='draft': raise HTTPException(409,'This case has already been confirmed')
    result=rules.triage(body.symptoms,body.modifiers,case['confidence'],0)
    level=result['level']; message=f"Reported signs are {level}. Please follow the next step. {config.DISCLAIMER}"
    saved=db.update_case(case_id,symptoms=body.symptoms,modifiers=body.modifiers,confirmed=True,level=level,urgent=result['urgent'],reasons=result['reasons'],message=message,status='open')
    db.add_event(case['animal_id'],case_id,'case','Farmer confirmed reported symptoms')
    paravet=_paravet_for(case['village_id'])
    if paravet: db.create_notification(paravet['user_id'],case_id,f"New {level} case needs review. {config.DISCLAIMER}")
    next_step='1962' if level=='red' else ('paravet' if level=='amber' else 'watch')
    if level=='red': db.create_notification(user['user_id'],case_id,'Simulated 1962/clinic notification prepared. This is guidance, not a diagnosis.','sms_sim')
    return {'case_id':case_id,'level':level,'urgent':result['urgent'],'reasons':result['reasons'],'message':message,'next':next_step,'ask_again':case['confidence']<0.6}
@router.get('/cases/{case_id}')
def get_case(case_id,user=Depends(current_user)):
    case=db.get_case(case_id); can_access_case(user,case); return case
@router.get('/paravet/queue')
def queue(user=Depends(require_role('paravet'))):
    assigned_villages = set(db.list_paravet_villages(user['user_id']))
    villages = {
        village['village_id']: village
        for village in db.list_villages()
    }

    cases = []
    for case in db.list_cases():
        if case['status'] not in ('open', 'acknowledged'):
            continue
        if case['village_id'] not in assigned_villages:
            continue

        village = villages.get(case['village_id'], {})
        cases.append({
            **case,
            'village': {
                'name': village.get('name'),
                'lat': village.get('lat'),
                'lon': village.get('lon'),
                'simulated': village.get('simulated', 1),
                'data_origin': village.get('data_origin'),
                'coord_quality': village.get('coord_quality'),
            },
        })

    route = order_queue(cases)

    route_by_id = {
        item['case_id']: item
        for item in route['items']
    }

    items = []
    for case in cases:
        route_item = route_by_id[case['case_id']]
        items.append({
            'order': route_item['order'],
            'case_id': case['case_id'],
            'animal_id': case['animal_id'],
            'level': case['level'],
            'urgent': case['urgent'],
            'heard_text': case['heard_text'],
            'village': case['village'],
            'leg_km': route_item['leg_km'],
        })

    items.sort(key=lambda item: item['order'])

    return {
        'items': items,
        'total_km': route['total_km'],
        'baseline_km': route['baseline_km'],
    }
@router.post('/cases/{case_id}/acknowledge')
def acknowledge(case_id,user=Depends(require_role('paravet'))):
    case=db.get_case(case_id); can_access_case(user,case)
    if case['status']!='open': raise HTTPException(409,'Only open cases can be acknowledged')
    db.update_case(case_id,status='acknowledged')
    animal = db.get_animal(case['animal_id'])
    if animal:
        db.create_notification(
            animal['owner_user_id'],
            case_id,
            'Your report has been acknowledged by the Paravet. They will review it. This is guidance, not a diagnosis.'
        )
    for n in db.list_notifications(user['user_id']):
        if n['case_id']==case_id and n['status']!='acknowledged': db.set_notification_status(n['notification_id'],'acknowledged')
    return db.get_case(case_id)
@router.post('/cases/{case_id}/visit-done')
def visit_done(case_id,user=Depends(require_role('paravet'))):
    case=db.get_case(case_id); can_access_case(user,case)
    if case['status']!='acknowledged': raise HTTPException(409,'A case must be acknowledged before visit completion')
    db.update_case(case_id,status='visited'); db.add_event(case['animal_id'],case_id,'visit_done','Paravet marked visit complete')
    animal=db.get_animal(case['animal_id']); db.create_notification(animal['owner_user_id'],case_id,'Did the paravet visit? Please confirm yes or no. This is guidance, not a diagnosis.')
    payout=db.create_payout(case_id,user['user_id'],config.VISIT_PAY)
    return {'case':db.get_case(case_id),'payout':payout}
@router.post('/cases/{case_id}/family-confirm')
def family_confirm(case_id:str,body:FamilyConfirmBody,user=Depends(require_role('farmer'))):
    case=db.get_case(case_id); can_access_case(user,case)
    if case['status']!='visited': raise HTTPException(409,'Family confirmation is available only after a visit is marked done')
    with db.connect() as c: row=c.execute('SELECT * FROM payouts WHERE case_id=? ORDER BY created_at DESC LIMIT 1',(case_id,)).fetchone()
    if not row: raise HTTPException(404,'Payout not found')
    status='pending_union_approval' if body.visited else 'flagged'
    payout=db.set_payout_status(row['payout_id'],status); db.add_event(case['animal_id'],case_id,'family_confirmed',f"Family confirmed visit: {body.visited}")
    return {'case_id':case_id,'visited':body.visited,'payout':payout}
def _escalate(case_id,user,new_status):
    case=db.get_case(case_id); can_access_case(user,case)
    if case['status'] not in ('open','acknowledged'): raise HTTPException(409,'This case cannot be escalated from its current status')
    db.update_case(case_id,status=new_status)
    clinic=db.list_users('union')
    if clinic: db.create_notification(clinic[0]['user_id'],case_id,f"Simulated clinic/1962 escalation: {case_id}. This is guidance, not a diagnosis.",'sms_sim')
    return db.get_case(case_id)
@router.post('/cases/{case_id}/needs-vet')
def needs_vet(case_id,user=Depends(require_role('paravet'))): return _escalate(case_id,user,'needs_vet')
@router.post('/cases/{case_id}/needs-transport')
def needs_transport(case_id,user=Depends(require_role('paravet'))): return _escalate(case_id,user,'needs_transport')
@router.get('/notifications')
def notifications(user=Depends(current_user)): return {'items':db.list_notifications(user['user_id'])}
@router.post('/notifications/{notification_id}/ack')
def ack_notification(notification_id,user=Depends(current_user)):
    n=db.get_notification(notification_id)
    if not n: raise HTTPException(404,'Notification not found')
    if n['to_user_id']!=user['user_id']: raise HTTPException(403,'This notification belongs to another user')
    if n['status']=='acknowledged': raise HTTPException(409,'Notification is already acknowledged')
    return db.set_notification_status(notification_id,'acknowledged')
