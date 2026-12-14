"""Verify local fallback against an independently pinned SHA-256. Not a digital signature."""
import json,hashlib,hmac,datetime
from dataclasses import dataclass
@dataclass(frozen=True)
class Verified:
 records:tuple
 scope:str
def verify(raw,pin,scope,now,max_age_s=86400):
 if not isinstance(raw,bytes) or len(raw)>1_000_000 or not isinstance(pin,str) or len(pin)!=64:raise ValueError('invalid snapshot')
 if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),pin):raise ValueError('digest mismatch')
 def unique(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise ValueError('duplicate key')
   d[k]=v
  return d
 d=json.loads(raw,object_pairs_hook=unique)
 if not isinstance(d,dict) or set(d)!= {'scope','created','records'} or d['scope']!=scope:raise ValueError('scope mismatch')
 if type(max_age_s) is not int or not 1<=max_age_s<=86400 or now.tzinfo is None:raise ValueError('bad clock policy')
 ts=datetime.datetime.fromisoformat(d['created'])
 if ts.tzinfo is None:raise ValueError('missing timezone')
 age=(now-ts).total_seconds()
 if not 0<=age<=max_age_s:raise ValueError('stale or future snapshot')
 if not isinstance(d['records'],list) or not 1<=len(d['records'])<=1000:raise ValueError('invalid records')
 seen=set();rows=[]
 for x in d['records']:
  if not isinstance(x,dict) or set(x)!= {'code','memory'} or not isinstance(x['code'],str) or not x['code'] or not isinstance(x['memory'],str) or not x['memory'] or x['code'] in seen:raise ValueError('invalid record')
  seen.add(x['code']);rows.append((x['code'],x['memory']))
 return Verified(tuple(rows),scope)
