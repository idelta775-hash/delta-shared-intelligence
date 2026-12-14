import threading
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from engine import RunRequest,run,last,cases,load
import learning
from preflight import inspect
app=FastAPI(title='Delta Shared Intelligence',docs_url=None,redoc_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['localhost','127.0.0.1','testserver'])
lock=threading.Lock()
@app.get('/health')
def health():return {'status':'ready','scope':'synthetic_lab','production':False}
@app.get('/api/preflight')
def preflight_status():return inspect()
@app.get('/api/results')
def results():return last() or {'status':'NOT_RUN','rows':[]}
@app.get('/api/learning')
def learning_summary():
 if not learning.RECORD.exists():return {'status':'NOT_PREPARED'}
 r=load(learning.RECORD)
 return {k:r.get(k) for k in ('status','marker','scope','writer','reader','synthetic_step_comparison','repeat','negative_control','cloud_read')}
@app.get('/api/fixtures')
def fixtures():return [{'id':x['id'],'ticket':x['ticket']} for x in cases()]
@app.post('/api/run')
def start(body:RunRequest,request:Request):
 if request.headers.get('origin') not in (None,'http://127.0.0.1:18783','http://localhost:18783'):raise HTTPException(403,'Origin refused')
 if inspect()['status']!='LOCAL_CONFIG_READY':raise HTTPException(503,'Configure the synthetic datapack first; see SETUP_CLOUD.md and /api/preflight')
 if not lock.acquire(blocking=False):raise HTTPException(409,'Evaluation already running')
 try:return run()
 finally:lock.release()
@app.get('/',response_class=HTMLResponse)
def index():return Path(__file__).with_name('index.html').read_text(encoding='utf8')
