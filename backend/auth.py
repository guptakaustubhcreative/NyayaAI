import os, secrets, hashlib, hmac
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from pymongo import MongoClient, ASCENDING
from pymongo.errors import DuplicateKeyError
router=APIRouter(prefix='/api')
@lru_cache
def db():
    d=MongoClient(os.getenv('MONGO_URI','mongodb://127.0.0.1:27017'),serverSelectionTimeoutMS=3000)['nyayaai']
    d.users.create_index('email',unique=True); d.sessions.create_index('token',unique=True); d.sessions.create_index('expires',expireAfterSeconds=0); d.history.create_index([('user',ASCENDING),('created',-1)])
    return d
class Credentials(BaseModel):
    email:str
    password:str

def digest(password,salt): return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
def token_hash(t): return hashlib.sha256(t.encode()).hexdigest()
def current(request:Request):
    t=request.cookies.get('nyaya_session',''); s=db().sessions.find_one({'token':token_hash(t),'expires':{'$gt':datetime.now(timezone.utc)}}) if t else None
    if not s: raise HTTPException(401,'Please sign in.')
    return s['user']
@router.post('/register')
def register(c:Credentials):
    if os.getenv('CLOUD_MODE')=='1' and os.getenv('ALLOW_REGISTRATION','0')!='1': raise HTTPException(403,'Registration disabled for this demo.')
    email=c.email.strip().lower()
    if '@' not in email or len(email)>254 or not 10<=len(c.password)<=128: raise HTTPException(400,'Valid email and password of 10–128 characters required.')
    salt=secrets.token_hex(16)
    try: db().users.insert_one({'email':email,'salt':salt,'password':digest(c.password,salt)})
    except DuplicateKeyError: raise HTTPException(409,'Account already exists.')
    return {'status':'registered'}
from fastapi import Response
@router.post('/login')
def login(c:Credentials,response:Response):
    u=db().users.find_one({'email':c.email.strip().lower()})
    if len(c.password)>128 or not u or not hmac.compare_digest(u['password'],digest(c.password,u['salt'])): raise HTTPException(401,'Invalid credentials.')
    t=secrets.token_urlsafe(32); db().sessions.insert_one({'token':token_hash(t),'user':u['email'],'expires':datetime.now(timezone.utc)+timedelta(hours=8)})
    response.set_cookie('nyaya_session',t,httponly=True,samesite='strict',secure=os.getenv('SECURE_COOKIE')=='1',max_age=28800)
    return {'email':u['email']}
@router.post('/logout')
def logout(request:Request,response:Response):
    db().sessions.delete_one({'token':token_hash(request.cookies.get('nyaya_session',''))}); response.delete_cookie('nyaya_session'); return {'status':'ok'}
@router.get('/me')
def me(user=Depends(current)): return {'email':user}
@router.get('/history')
def history(user=Depends(current)): return list(db().history.find({'user':user},{'_id':0,'user':0}).sort('created',-1).limit(30))
@router.delete('/history')
def clear(user=Depends(current)): db().history.delete_many({'user':user}); return {'status':'ok'}
def save(user,query,result):
    if os.getenv('CLOUD_MODE')=='1' and os.getenv('SAVE_HISTORY','0')!='1': return
    db().history.insert_one({'user':user,'query':query,'summary':result['summary'],'created':datetime.now(timezone.utc)})
