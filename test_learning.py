import json,pytest
import learning,engine,app
from fastapi.testclient import TestClient
def test_simulator():
 r=learning.run_first();assert r['resolved'] and len(r['steps'])==6 and not r['real_action']
def test_reuse():
 r=learning.run_repeat({'status':'VERIFIED','memory_sha256':engine.sha(learning.MEMORY)})
 assert r['resolved'] and len(r['steps'])==5 and not r['real_action']
@pytest.mark.parametrize('record,voltage',[({},0),({'status':'VERIFIED','memory_sha256':'wrong'},0),({'status':'VERIFIED','memory_sha256':engine.sha(learning.MEMORY)},12)])
def test_reject(record,voltage):
 assert learning.run_repeat(record,voltage)['decision']=='WAIT'
def test_durable_write_intent(tmp_path,monkeypatch):
 monkeypatch.setattr(learning,'RECORD',tmp_path/'record.json')
 learning.prepare()
 with pytest.raises(RuntimeError):learning.prepare()
 learning.reserve()
 assert engine.load(learning.RECORD)['status']=='WRITE_REQUESTED_UNVERIFIED'
 with pytest.raises(RuntimeError):learning.reserve()
def test_learning_route(monkeypatch,tmp_path):
 monkeypatch.setattr(learning,'RECORD',tmp_path/'learning.json')
 c=TestClient(app.app)
 assert c.get('/api/learning').json()['status']=='NOT_PREPARED'
 learning.prepare()
 r=c.get('/api/learning').json()
 assert r['status']=='PENDING_INTERACTIVE_APPROVAL' and 'memory_text' not in r
