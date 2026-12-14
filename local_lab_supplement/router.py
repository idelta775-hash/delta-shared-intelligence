"""Pure candidate-selection policy. No network, model, or operational actions."""
from dataclasses import dataclass
from typing import Literal
@dataclass(frozen=True)
class Selection:
 source:str
 candidates:tuple[str,...]
 status:str
def route(catalog,*,primary_status:Literal['OK','UNAVAILABLE','INVALID'],primary=(),fallback=(),fallback_verified=False,limit=5,small_limit=6):
 # Catalog must have been verified by caller. No automatic approvals.
 if not isinstance(catalog,dict) or not catalog or any(not isinstance(k,str) or not k or not isinstance(v,str) or not v for k,v in catalog.items()):
  return Selection('none',(),'INVALID_CATALOG')
 if type(limit) is not int or not 1<=limit<=5 or type(small_limit) is not int or not 0<=small_limit<=6:
  return Selection('none',(),'INVALID_POLICY')
 if primary_status not in ('OK','UNAVAILABLE','INVALID') or primary_status=='INVALID':
  return Selection('none',(),'INVALID_PRIMARY')
 def checked(xs):
  if not isinstance(xs,(tuple,list)) or any(not isinstance(k,str) or k not in catalog for k in xs) or len(set(xs))!=len(xs):return None
  return tuple(xs[:limit])
 if primary_status=='OK':
  a=checked(primary)
  if a is None:return Selection('none',(),'INVALID_PRIMARY')
  if len(catalog)<=small_limit:return Selection('verified_catalog',tuple(catalog),'REVIEW_REQUIRED')
  return Selection('meko',a,'REVIEW_REQUIRED' if a else 'NO_EVIDENCE')
 if fallback_verified is not True:return Selection('none',(),'FALLBACK_UNVERIFIED')
 a=checked(fallback)
 if a is None:return Selection('none',(),'INVALID_FALLBACK')
 return Selection('fts_snapshot',a,'REVIEW_REQUIRED' if a else 'NO_EVIDENCE')
