import json,uuid
from preflight import inspect
from pathlib import Path
import engine
def cfg(tmp):
 def uid():return str(uuid.uuid4())
 exe=tmp/'fake_codex.exe';exe.touch()
 home=tmp/'codex';home.mkdir()
 return dict(datapack_id=uid(),conversation_id=uid(),auditor_conversation_id=uid(),codex_exe=str(exe),codex_home=str(home),registry={k:dict(document_id=uid(),chunk_id=uid(),sha256='a'*64) for k in engine.FAMILIES},memory=dict(id=uid(),sha256='b'*64))
def save(tmp,c):
 p=tmp/'local_config.json';p.write_text(json.dumps(c));return p
def test_missing(tmp_path):assert inspect(tmp_path/'missing.json')['status']=='SETUP_REQUIRED'
def test_valid(tmp_path):
 r=inspect(save(tmp_path,cfg(tmp_path)));assert r['status']=='LOCAL_CONFIG_READY' and not r['live_cloud_verified']
def test_same_conversation(tmp_path):
 c=cfg(tmp_path);c['auditor_conversation_id']=c['conversation_id'];assert inspect(save(tmp_path,c))['status']=='INVALID_CONFIG'
def test_hash(tmp_path):
 c=cfg(tmp_path);c['memory']['sha256']='bad';assert not inspect(save(tmp_path,c))['checks']['approved_memory_reference']
def test_duplicate_chunk(tmp_path):
 c=cfg(tmp_path);c['registry']['DNS']['chunk_id']=c['registry']['POWER']['chunk_id'];assert not inspect(save(tmp_path,c))['checks']['six_record_registry']
def test_missing_exe(tmp_path):
 c=cfg(tmp_path);c['codex_exe']=str(tmp_path/'absent');assert not inspect(save(tmp_path,c))['checks']['codex_executable_exists']
def test_invalid_json(tmp_path):
 p=tmp_path/'local_config.json';p.write_text('{');assert inspect(p)['status']=='INVALID_CONFIG'
def test_endpoint():
 from fastapi.testclient import TestClient
 from app import app
 r=TestClient(app).get('/api/preflight');assert r.status_code==200 and r.json()['status']=='SETUP_REQUIRED'
def test_run_unconfigured():
 from fastapi.testclient import TestClient
 from app import app
 r=TestClient(app).post('/api/run',json={'mode':'synthetic_live'});assert r.status_code==503

def test_compact_conversation_ids(tmp_path):
 c=cfg(tmp_path)
 c['conversation_id']=uuid.UUID(c['conversation_id']).hex
 c['auditor_conversation_id']=uuid.UUID(c['auditor_conversation_id']).hex
 assert inspect(save(tmp_path,c))['status']=='LOCAL_CONFIG_READY'
