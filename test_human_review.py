import hashlib,pytest
from human_review import proposal,verified_intent
def test_approved_facts():
 assert proposal(True,True,0,12,True)
@pytest.mark.parametrize('args',[(False,True,0,12,True),(True,False,0,12,True),(True,True,12,12,True),(True,True,0,5,True),(True,True,0,12,False)])
def test_incompatible(args):assert proposal(*args) is None
def test_tampered():
 t=proposal(True,True,0,12,True);r={'status':'HUMAN_ATTESTED_PENDING_WRITE','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()}
 assert verified_intent(r)==t
 r['memory']+=' changed'
 with pytest.raises(RuntimeError):verified_intent(r)
def test_uncertain_write():
 t=proposal(True,True,0,12,True)
 with pytest.raises(RuntimeError):verified_intent({'status':'WRITE_REQUESTED_UNVERIFIED','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()})

from human_review import reserve_write
import json,concurrent.futures
def test_reserve_once(tmp_path):
 t=proposal(True,True,0,12,True)
 f=tmp_path/'approval.json';f.write_text(json.dumps({'status':'HUMAN_ATTESTED_PENDING_WRITE','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()}))
 def attempt(_):
  try:reserve_write(f);return True
  except (RuntimeError,FileExistsError):return False
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:r=list(pool.map(attempt,range(16)))
 assert sum(r)==1
 assert json.loads(f.read_text())['status']=='WRITE_REQUESTED_UNVERIFIED'
 assert f.with_name(f.name+'.write-intent').exists()
def test_uncertain_reservation_blocks(tmp_path):
 t=proposal(True,True,0,12,True)
 f=tmp_path/'approval.json';f.write_text(json.dumps({'status':'HUMAN_ATTESTED_PENDING_WRITE','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()}))
 f.with_name(f.name+'.write-intent').write_text('{}')
 with pytest.raises(FileExistsError):reserve_write(f)
 assert json.loads(f.read_text())['status']=='HUMAN_ATTESTED_PENDING_WRITE'

from human_review import verify_reserved
def test_reserved_readback(tmp_path):
 t=proposal(True,True,0,12,True)
 f=tmp_path/'approval.json';f.write_text(json.dumps({'status':'HUMAN_ATTESTED_PENDING_WRITE','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()}))
 reserve_write(f)
 assert verify_reserved(f)['memory']==t
 r=json.loads(f.read_text());r['memory']+=' altered';f.write_text(json.dumps(r))
 with pytest.raises(RuntimeError):verify_reserved(f)
