"""Synthetic learning cycle. Writes to Meko require interactive Codex approval."""
import argparse,datetime,hashlib,json,os,subprocess,time
from pathlib import Path
from pydantic import BaseModel,ConfigDict
from typing import Literal
import engine
ROOT=Path(__file__).resolve().parent
RECORD=ROOT/'learning_state.json'
MARKER='DSI-V23-POWER-LEARN-001'
MEMORY=MARKER+' | SYNTHETIC SIMULATOR ONLY | indicators off; boot failed; virtual supply 0 V; rated 12 V | simulated known-good 12 V supply restored startup | reuse only when current facts match and verify startup; never perform real electrical or device changes automatically | approved synthetic laboratory replay.'
QUERY=MARKER+' virtual power supply zero volts known-good replacement restored startup'
AUDITOR='dsi-auditor'
class Observation(BaseModel):
 model_config=ConfigDict(extra='forbid',strict=True)
 indicators_off:bool
 boot_failed:bool
 measured_v:Literal[0,12]
 rated_v:Literal[12]
class Sim:
 def __init__(self,voltage=0):self.v=voltage;self.booted=voltage==12;self.steps=[]
 def observe(self):self.steps.append('observe_indicators_and_startup');return (not self.booted,not self.booted)
 def measure(self):self.steps.append('measure_virtual_supply');return self.v
 def spec(self):self.steps.append('consult_synthetic_device_rating');return 12
 def diagnose(self,measured,rated):self.steps.append('compare_virtual_supply_to_rating');return measured==0 and rated==12
 def replace_virtual(self):self.steps.append('simulate_known_good_supply');self.v=12;self.booted=True
 def verify(self):self.steps.append('verify_virtual_startup');return self.booted and self.v==12
def run_first():
 t=time.perf_counter();s=Sim();off,failed=s.observe();v=s.measure();rated=s.spec();obs=Observation(indicators_off=off,boot_failed=failed,measured_v=v,rated_v=rated)
 assert obs.indicators_off and obs.boot_failed and s.diagnose(v,rated)
 s.replace_virtual();assert s.verify()
 return {'observation':obs.model_dump(),'resolved':True,'steps':s.steps,'elapsed_local_ms':round((time.perf_counter()-t)*1000,4),'real_action':False}
def run_repeat(record,voltage=0):
 t=time.perf_counter();s=Sim(voltage);off,failed=s.observe();v=s.measure()
 s.steps.append('match_current_facts_to_verified_cloud_record')
 if record.get('status')!='VERIFIED' or record.get('memory_sha256')!=engine.sha(MEMORY) or not (off and failed and v==0):
  return {'decision':'WAIT','resolved':False,'steps':s.steps,'real_action':False}
 s.replace_virtual();assert s.verify()
 return {'decision':'REUSE_SYNTHETIC_FIX','resolved':True,'steps':s.steps,'elapsed_local_ms':round((time.perf_counter()-t)*1000,4),'real_action':False}
def prepare():
 if RECORD.exists():raise RuntimeError('Learning record already exists; never duplicate an uncertain write')
 f=run_first()
 r={'status':'PENDING_INTERACTIVE_APPROVAL','created':engine.utc(),'scope':'fixed synthetic power fixture; no real electrical work; simulated outcome, not production repair','marker':MARKER,'memory_text':MEMORY,'memory_sha256':engine.sha(MEMORY),'first':f,'approval':'individual official Codex tool approval required; owner authorized synthetic laboratory work; do not claim a real customer or human repair'}
 engine.write(RECORD,r);return r
def request():
 r=engine.load(RECORD);c=engine.config()
 if r['status']!='PENDING_INTERACTIVE_APPROVAL':raise RuntimeError('Not eligible for write request')
 auditor=c.get('auditor_conversation_id')
 if not auditor:raise ValueError('Set your synthetic auditor conversation ID in local_config.json')
 import uuid;uuid.UUID(auditor)
 return 'Use only meko_contextcon.memory_add. datapack_id '+c['datapack_id']+', conversation_id '+auditor+', agent_id '+AUDITOR+'. Add exactly ONE memory, exact text: '+MEMORY+' Request individual interactive approval. No retries on uncertain outcome, no other tools or writes. Return actual memory ID and status.'
def reserve():
 r=engine.load(RECORD)
 if r['status']!='PENDING_INTERACTIVE_APPROVAL':raise RuntimeError('Existing write intent; verify instead of retrying')
 r['status']='WRITE_REQUESTED_UNVERIFIED'
 r['reserved_at']=engine.utc()
 engine.write(RECORD,r)
 return r
def verify():
 r=engine.load(RECORD);c=engine.config()
 if r['status']!='WRITE_REQUESTED_UNVERIFIED':raise RuntimeError('No reserved write to reconcile, or already verified')
 import uuid
 d=ROOT/'state'/('learning_verify_'+uuid.uuid4().hex);d.mkdir(parents=True,exist_ok=False)
 p='Use only meko_contextcon.context_search, exactly one read-only call. datapack_id '+c['datapack_id']+', conversation_id '+c['conversation_id']+', agent_id dsi-diagnostic, force_source memory, limit 5, exact query: '+QUERY+'. No other tools or writes or retries. Return count only.'
 v=engine.call(c,d,'verify',p,True)
 assert len(v['events'])==1
 i=v['events'][0];a=i.get('arguments',{})
 assert i.get('server')=='meko_contextcon' and i.get('tool')=='context_search' and i.get('status')=='completed' and not i.get('error')
 assert a.get('datapack_id')==c['datapack_id'] and a.get('conversation_id')==c['conversation_id'] and a.get('agent_id')=='dsi-diagnostic' and a.get('force_source')=='memory' and a.get('query')==QUERY and a.get('limit')==5
 hits=engine.result(i)['results'].get('memory') or []
 match=[h for h in hits if h.get('memory')==MEMORY and h.get('metadata',{}).get('meko_datapack_id')==c['datapack_id'] and h.get('agent_id')==AUDITOR]
 if len(match)!=1:raise RuntimeError('Exact unique approved memory not verified; no promotion')
 import uuid;uuid.UUID(match[0]['id'])
 r.update(status='VERIFIED',verified_at=engine.utc(),memory_id=match[0]['id'],cloud_read=engine.summarize(v),writer=AUDITOR,reader='dsi-diagnostic',approval_receipt='exact record verified by separate read-only Codex process; interactive write was requested separately')
 r['repeat']=run_repeat(r);r['negative_control']=run_repeat(r,12)
 r['synthetic_step_comparison']={'first':len(r['first']['steps']),'repeat':len(r['repeat']['steps']),'definition':'executed local simulator method steps; excludes Cloud retrieval, not proof of faster real repairs'}
 assert r['repeat']['resolved'] and r['negative_control']['decision']=='WAIT'
 engine.write(RECORD,r);return r
def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['prepare','request','approve','verify','status']);a=ap.parse_args()
 if a.action=='prepare':o=prepare()
 elif a.action=='request':o={'prompt':request()}
 elif a.action=='approve':
  c=engine.config();env=dict(os.environ,CODEX_HOME=c['codex_home']);print('Individual approval required. Do not repeat on uncertain outcome.',flush=True)
  prompt=request();reserve()
  raise SystemExit(subprocess.run([c['codex_exe'],'--sandbox','read-only',prompt],env=env,cwd=ROOT).returncode)
 elif a.action=='verify':o=verify()
 else:o=engine.load(RECORD)
 print(json.dumps(o,ensure_ascii=True,indent=2),flush=True)
if __name__=='__main__':main()
