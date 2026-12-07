"""FastAPI application entry point."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from . import db, seed
from .routes_core import router as core_router
from .routes_union import router as union_router
from .routes_record import router as record_router
from .routes_extra import router as extra_router

load_dotenv()
app=FastAPI(title='JeevSanket API',version='1.0.0',description='Voice-first livestock health helper prototype')
BASE_DIR=Path(__file__).resolve().parent.parent
app.mount('/static',StaticFiles(directory=str(BASE_DIR/'static')),name='static')
@app.on_event('startup')
def startup():
    db.init(); seed.load_if_empty()
app.include_router(core_router)
app.include_router(union_router)
app.include_router(record_router)
app.include_router(extra_router)
@app.get('/health',tags=['system'])
def health(): return {'status':'ok','service':'JeevSanket','version':'1.0.0','data_mode':seed.data_mode()}
@app.get('/',include_in_schema=False)
def home(): return {'message':'JeevSanket API is running. Open /docs for the API.'}
