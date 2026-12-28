from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from .db import Session, init_db

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get('/health')
def health():
    with Session() as db:
        db.execute(text('SELECT 1 FROM imports LIMIT 1'))
    return {'status':'ok'}

import hashlib, os, secrets
from pathlib import Path
from fastapi import Request, Form, UploadFile, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from .db import Batch
from .ingest import ingest, LIMIT

root=Path(__file__).resolve().parent
templates=Jinja2Templates(directory=root/'templates')

@app.middleware('http')
async def workspace(request:Request, call_next):
    token=request.cookies.get('pt') or secrets.token_hex(32)
    request.state.owner=hashlib.sha256(token.encode()).hexdigest()
    if request.method=='POST':
        if request.headers.get('sec-fetch-site')=='cross-site':
            return Response(status_code=403)
        if int(request.headers.get('content-length','0'))>LIMIT+65536:
            return Response('Upload too large',status_code=413)
    response=await call_next(request)
    if not request.cookies.get('pt'):
        response.set_cookie('pt',token,httponly=True,samesite='strict',secure=os.getenv('SECURE_COOKIE')=='true',max_age=2592000)
    response.headers['Cache-Control']='no-store'
    return response

from fastapi import Response

@app.get('/')
def home(request:Request,error:str=''):
    with Session() as db:
        batches=db.scalars(select(Batch).filter_by(owner=request.state.owner).order_by(Batch.id.desc())).all()
        return templates.TemplateResponse(request,'home.html',dict(batches=batches,error=error,limit=LIMIT))

@app.post('/import')
def upload(request:Request,file:UploadFile|None=None,sample:bool=Form(False),
           convention:bool=Form(False),repeat:bool=Form(False)):
    from urllib.parse import urlencode
    try:
        if sample:
            name='messy-properties.csv'
            data=(root.parent/'data'/name).read_bytes()
        elif file:
            name=Path(file.filename or 'upload.csv').name
            data=file.file.read(LIMIT+1)
        else:
            raise ValueError('Choose a CSV file first.')
        bid=ingest(request.state.owner,name,data,convention,repeat)
        return RedirectResponse('/?batch='+str(bid),303)
    except ValueError as exc:
        return RedirectResponse('/?'+urlencode({'error':str(exc)}),303)
