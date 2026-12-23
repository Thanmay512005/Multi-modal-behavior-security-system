from datetime import datetime, timezone
import pyotp
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from . import storage
from .features import validate_features
from .risk import score

app=FastAPI(title='Sentinel Behavioural Security API',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:8080','http://localhost:5173'],allow_methods=['*'],allow_headers=['*'])
class UserIn(BaseModel):
    user_id:str=Field(min_length=3,max_length=40,pattern='^[a-zA-Z0-9_-]+$')
    display_name:str=Field(min_length=2,max_length=80)
class Capture(BaseModel):
    user_id:str
    features:dict[str,float]
class Otp(BaseModel):
    user_id:str
    code:str=Field(min_length=6,max_length=8)
@app.on_event('startup')
def startup(): storage.init_db()
@app.get('/api/health')
def health(): return {'status':'ok','service':'sentinel-api'}
@app.get('/api/users')
def list_users(): return {'users':storage.users()}
@app.post('/api/users',status_code=201)
def add_user(p:UserIn):
    if storage.user(p.user_id): raise HTTPException(409,'User ID already exists')
    storage.create_user(p.user_id,p.display_name.strip()); return {'user_id':p.user_id,'display_name':p.display_name}
@app.post('/api/enroll')
def enroll(p:Capture):
    if not storage.user(p.user_id): raise HTTPException(404,'Create a profile first')
    try: f=validate_features(p.features)
    except ValueError as e: raise HTTPException(422,str(e))
    storage.add_sample(p.user_id,f); count=len(storage.samples(p.user_id))
    return {'baseline_samples':count,'ready_to_verify':count>=3,'recommended_samples':8}
@app.post('/api/verify')
def verify(p:Capture):
    if not storage.user(p.user_id): raise HTTPException(404,'Profile not found')
    try: result=score(storage.samples(p.user_id),validate_features(p.features))
    except ValueError as e: raise HTTPException(422,str(e))
    risk=result['risk_score']; verdict='trusted' if risk<30 else 'caution' if risk<65 else 'step_up_required'
    result.update({'verdict':verdict,'challenge_required':risk>=65})
    storage.add_event(p.user_id,risk,verdict,result); return result
@app.post('/api/step-up/setup')
def setup(p:dict):
    u=storage.user(str(p.get('user_id','')))
    if not u: raise HTTPException(404,'Profile not found')
    secret=pyotp.random_base32(); storage.save_secret(u['user_id'],secret)
    return {'secret':secret,'otpauth_uri':pyotp.TOTP(secret).provisioning_uri(name=u['display_name'],issuer_name='Sentinel')}
@app.post('/api/step-up/confirm')
def confirm(p:Otp):
    u=storage.user(p.user_id)
    if not u or not u['totp_secret']: raise HTTPException(400,'Set up authenticator first')
    if not pyotp.TOTP(u['totp_secret']).verify(p.code,valid_window=1): raise HTTPException(401,'Invalid or expired code')
    return {'verified':True,'verified_at':datetime.now(timezone.utc).isoformat()}
@app.get('/api/events/{uid}')
def history(uid:str):
    if not storage.user(uid): raise HTTPException(404,'Profile not found')
    return {'events':storage.events(uid)}
