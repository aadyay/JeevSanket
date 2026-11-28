"""Small HMAC bearer-token authentication and role/ownership checks."""
import base64, hashlib, hmac, json, os, time
from dotenv import load_dotenv
load_dotenv()
from fastapi import Depends, Header, HTTPException
from . import db
SECRET=os.getenv('APP_SECRET')
if not SECRET:
    raise RuntimeError('APP_SECRET is missing. Copy .env.example to .env and set a private random secret.')

def _b64(data): return base64.urlsafe_b64encode(data).decode().rstrip('=')
def create_token(user):
    payload={'sub':user['user_id'],'exp':int(time.time())+60*60*12}
    body=_b64(json.dumps(payload,separators=(',',':')).encode())
    sig=_b64(hmac.new(SECRET.encode(),body.encode(),hashlib.sha256).digest())
    return body+'.'+sig

def current_user(authorization: str|None=Header(default=None)):
    if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Bearer token required')
    token=authorization[7:]
    try:
        body,sig=token.split('.',1); expected=_b64(hmac.new(SECRET.encode(),body.encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(sig,expected): raise ValueError('signature')
        payload=json.loads(base64.urlsafe_b64decode(body+'='*((4-len(body)%4)%4)))
        if payload['exp']<int(time.time()): raise ValueError('expired')
        user=db.get_user(payload['sub'])
        if not user: raise ValueError('user')
        return user
    except Exception: raise HTTPException(401,'Invalid or expired token')

def require_role(*roles):
    def dependency(user=Depends(current_user)):
        if roles and user['role'] not in roles: raise HTTPException(403,'You do not have permission for this action')
        return user
    return dependency

def can_access_animal(user,animal):
    if not animal: raise HTTPException(404,'Animal not found')
    if user['role']=='union': return True
    if user['role']=='farmer' and animal['owner_user_id']==user['user_id']: return True
    if user['role']=='paravet' and animal['village_id'] in db.list_paravet_villages(user['user_id']): return True
    raise HTTPException(403,'You cannot access this animal')

def can_access_case(user,case):
    if not case: raise HTTPException(404,'Case not found')
    animal=db.get_animal(case['animal_id']); can_access_animal(user,animal)
    return True
