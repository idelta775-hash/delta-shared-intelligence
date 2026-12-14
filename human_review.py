"""Human escalation for a fixed virtual ISP case. Operator must personally enter observations.
No real device actions. No automatic Cloud writes. A local receipt is not a Cloud receipt."""
import argparse,hashlib,json,os,subprocess,sys,datetime
from pathlib import Path
P=Path(__file__).resolve().parent
# Runtime source package places this module beside engine.py.
import engine
STATE=P/'human_approval.json'
MARK='DSI-HUMAN-POWER-ESCALATION-001'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def proposal(indicators_off,boot_failed,measured,rated,observed_restart):
 if not (indicators_off is True and boot_failed is True and measured==0 and rated==12 and observed_restart is True):
  return None
 return MARK+' | SYNTHETIC VIRTUAL OPERATOR REVIEW | Operator reported indicators off and failed startup; virtual supply measured 0 V, rated 12 V; operator confirmed virtual startup after simulated known-good supply. Reuse only when present observations match. No real device actions.'
def save_new(path,d):
 with path.open('x',encoding='utf8') as f:json.dump(d,f,indent=2)
def prepare():
 if not sys.stdin.isatty():raise RuntimeError('Interactive human terminal required')
 if STATE.exists():raise RuntimeError('Review already exists; inspect rather than overwrite')
 print('Human escalation: initial ticket has no confirmed supply measurement. Inspect only the virtual case. This is not electrical work.')
 print('Virtual fixture observations: LEDs off, startup failed, virtual reading 0 V / virtual rating 12 V; virtual known-good supply restores startup.')
 print('Enter your own observations after reviewing the virtual fixture. Reject if not confirmed.')
 off=input('Indicators off? [yes/no] ').strip().lower()=='yes'
 fail=input('Startup failed? [yes/no] ').strip().lower()=='yes'
 measured=int(input('Virtual measured volts: '));rated=int(input('Virtual rated volts: '))
 restart=input('Virtual startup restored? [yes/no] ').strip().lower()=='yes'
 t=proposal(off,fail,measured,rated,restart)
 if not t:print('WAIT: insufficient observations. No memory request.');return
 print(t)
 if input('Type APPROVE SYNTHETIC FIX to approve this exact record: ').strip()!='APPROVE SYNTHETIC FIX':
  print('Rejected; no memory request.');return
 save_new(STATE,{'status':'HUMAN_ATTESTED_PENDING_WRITE','created':utc(),'actor':'interactive_operator_self_attested','scope':'synthetic virtual review, not authenticated technician identity','memory':t,'sha256':hashlib.sha256(t.encode()).hexdigest()})
 print('Local approval saved. Use write for individual official MCP approval.')
def verified_intent(r):
 t=r.get('memory','')
 if r.get('status')!='HUMAN_ATTESTED_PENDING_WRITE' or t!=proposal(True,True,0,12,True) or hashlib.sha256(t.encode()).hexdigest()!=r.get('sha256'):raise RuntimeError('Invalid or already reserved record')
 return t
def config():
 return engine.config()
def reserve_write(path):
 # Reserve before reading the record: losing concurrent writers never open it.
 lock=path.with_name(path.name+'.write-intent')
 save_new(lock,{'created':utc(),'status':'RESERVATION_INCOMPLETE_NO_RETRY'})
 r=engine.load(path);t=verified_intent(r)
 with lock.open('w',encoding='utf8') as out:
  json.dump({'created':utc(),'sha256':r['sha256'],'status':'RESERVED_NO_AUTOMATIC_RETRY'},out);out.flush();os.fsync(out.fileno())
 r['status']='WRITE_REQUESTED_UNVERIFIED';r['reserved_at']=utc()
 engine.write(path,r)
 return t
def write():
 if not sys.stdin.isatty():raise RuntimeError('Interactive terminal required')
 c=config();t=reserve_write(STATE)
 prompt='Use only meko_contextcon.memory_add. datapack_id '+c['datapack_id']+', conversation_id '+c['auditor_conversation_id']+', agent_id dsi-auditor. Add exactly ONE memory, exact text: '+t+' Request individual interactive approval. No retries, other tools or writes. Return actual memory ID and status.'
 env=dict(os.environ,CODEX_HOME=c['codex_home'])
 subprocess.run([c['codex_exe'],'--sandbox','read-only',prompt],env=env,cwd=P,check=True)
 print('Write requested. Use verify before claiming success. Never reissue an uncertain write.')
def verify_reserved(path):
 r=engine.load(path)
 lock=engine.load(path.with_name(path.name+'.write-intent'))
 if r.get('status')!='WRITE_REQUESTED_UNVERIFIED' or r.get('memory')!=proposal(True,True,0,12,True) or hashlib.sha256(r['memory'].encode()).hexdigest()!=r.get('sha256') or lock.get('sha256')!=r.get('sha256') or lock.get('status')!='RESERVED_NO_AUTOMATIC_RETRY':
  raise RuntimeError('Unverified or altered write reservation')
 return r
def verify():
 r=verify_reserved(STATE);c=config()
 import uuid
 d=P/'state'/('human_verify_'+uuid.uuid4().hex);d.mkdir(parents=True)
 q=MARK+' virtual operator review startup supply'
 p='Use only meko_contextcon.context_search exactly once read-only. datapack_id '+c['datapack_id']+', conversation_id '+c['conversation_id']+', agent_id dsi-diagnostic, force_source memory, limit 5, exact query: '+q+'. No other tools or writes. Return count only.'
 v=engine.call(c,d,'read',p,True);assert len(v['events'])==1
 i=v['events'][0];a=i['arguments'];assert i['server']=='meko_contextcon' and i['tool']=='context_search' and i['status']=='completed' and not i.get('error')
 assert a['datapack_id']==c['datapack_id'] and a['conversation_id']==c['conversation_id'] and a['agent_id']=='dsi-diagnostic' and a['force_source']=='memory' and a['query']==q and a['limit']==5
 hits=[h for h in engine.result(i)['results']['memory'] if h.get('agent_id')=='dsi-auditor' and h.get('memory')==r['memory'] and h.get('metadata',{}).get('meko_datapack_id')==c['datapack_id'] and h.get('id')]
 assert len(hits)==1
 r['status']='HUMAN_ATTESTED_CLOUD_VERIFIED';r['verified_at']=utc();r['memory_id']=hits[0]['id'];r['read_metrics']=engine.summarize(v);engine.write(STATE,r);print('Exact approved operator record retrieved by separate diagnostic identity.')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('action',choices=['prepare','write','verify']);cmd=a.parse_args().action
 {'prepare':prepare,'write':write,'verify':verify}[cmd]()
