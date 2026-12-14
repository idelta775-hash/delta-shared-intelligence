"""Local readiness checks only. Never reads OAuth files or contacts the network."""
import json, re, uuid, sys
from pathlib import Path
import engine
P=Path(__file__).resolve().parent
def inspect(path=None):
 path=Path(path or P/'local_config.json')
 checks={}
 def check(name,fn):
  try:checks[name]=bool(fn())
  except Exception:checks[name]=False
 check('python_supported',lambda:sys.version_info >= (3,12))
 check('synthetic_fixtures',lambda:len(engine.cases())>=30)
 if not path.is_file():
  return {'status':'SETUP_REQUIRED','checks':dict(checks,configuration_present=False),'live_cloud_verified':False}
 check('configuration_present',path.is_file)
 try:c=engine.load(path)
 except Exception:return {'status':'INVALID_CONFIG','checks':dict(checks,configuration_parsed=False),'live_cloud_verified':False}
 if not isinstance(c,dict):return {'status':'INVALID_CONFIG','checks':dict(checks,configuration_parsed=False),'live_cloud_verified':False}
 def valid_uuid(v):return isinstance(v,str) and v.lower() in (str(uuid.UUID(v)),uuid.UUID(v).hex)
 def digest(v):return isinstance(v,str) and bool(re.fullmatch('[0-9a-f]{64}',v))
 check('datapack_id',lambda:valid_uuid(c['datapack_id']))
 check('distinct_conversations',lambda:valid_uuid(c['conversation_id']) and valid_uuid(c['auditor_conversation_id']) and uuid.UUID(c['conversation_id'])!=uuid.UUID(c['auditor_conversation_id']))
 check('codex_executable_exists',lambda:Path(c['codex_exe']).is_absolute() and Path(c['codex_exe']).is_file())
 check('codex_home_exists',lambda:Path(c['codex_home']).is_absolute() and Path(c['codex_home']).is_dir())
 check('six_record_registry',lambda:set(c['registry'])==set(engine.FAMILIES) and all(valid_uuid(x['document_id']) and valid_uuid(x['chunk_id']) and digest(x['sha256']) for x in c['registry'].values()) and len({x['chunk_id'] for x in c['registry'].values()})==6)
 check('approved_memory_reference',lambda:valid_uuid(c['memory']['id']) and digest(c['memory']['sha256']))
 return {'status':'LOCAL_CONFIG_READY' if all(checks.values()) else 'INVALID_CONFIG','checks':checks,'live_cloud_verified':False}
if __name__=='__main__':
 r=inspect();print(json.dumps(r,indent=2))
 raise SystemExit(0 if r['status']=='LOCAL_CONFIG_READY' else 2)
