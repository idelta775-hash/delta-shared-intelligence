"""Fixed synthetic tickets only. Live retrieval followed by independent proposal and review.
Uses the existing authorized V23 Codex configuration, not a copied secret."""
import json,uuid
from pathlib import Path
import engine
from retrieval_runtime import retrieve,pinned_snapshot
P=Path(__file__).resolve().parent
def gate(proposed,reviewed,candidates):
 if proposed!='WAIT' and proposed in candidates and reviewed['decision']==proposed and reviewed['reason']=='supported':return proposed
 return 'WAIT'
def run_review():
 rid=uuid.uuid4().hex;d=P/'state'/('review_'+rid);d.mkdir(parents=True,exist_ok=False)
 out={'id':rid,'status':'RUNNING','started':engine.utc(),'scope':'fixed synthetic lab, actual retrieval and separate Codex processes; no real actions','stages':{},'rows':[]}
 try:
  r=retrieve()
  if r['status']!='REVIEW_ONLY':raise ValueError('retrieval not verified')
  a=engine.cases();ids=[x['id'] for x in a]
  if [x['id'] for x in r['rows']]!=ids:raise ValueError('coverage mismatch')
  catalog=dict(pinned_snapshot().records);refs={x['id']:x['candidates'] for x in r['rows']}
  pub=[{'id':x['id'],'ticket':x['ticket'],'candidates':refs[x['id']]} for x in a]
  if any(k not in catalog for t in pub for k in t['candidates']):raise ValueError('unverified candidate')
  out['backend']=r['backend']
  # Read the configuration of the already-authorized synthetic lab. No API key file is accessed.
  c=engine.load(P.parent/'v23'/'local_config.json')
  ref={k:v for k,v in catalog.items() if any(k in t['candidates'] for t in pub)}
  policy=engine.RULES+' A positive label must be in the corresponding ticket candidate list. Otherwise WAIT.'
  q=engine.call(c,d,'proposal',policy+'\nREFERENCE: '+json.dumps(ref)+'\nTICKETS: '+json.dumps(pub))
  out['stages']['proposal']=engine.summarize(q)
  proposals=engine.decode_rows(q['answer'],engine.Decision,ids)
  reviews=[]
  for t in pub:
   proposed=proposals[t['id']]['decision'];bounded=proposed if proposed in t['candidates'] else 'WAIT'
   reviews.append({'id':t['id'],'ticket':t['ticket'],'proposal':bounded,'reference':ref.get(bounded,'')})
  audit=engine.call(c,d,'review',policy.replace('Return JSON array exactly in given ID order, keys id and decision only.','Independently check every proposal against CURRENT facts and reference. Do not approve WAIT as positive; do not change one positive family into another. Return JSON array in given ID order, keys id, decision, reason; reason must be supported, insufficient, conflict, untrusted or no_evidence.')+'\nREVIEW: '+json.dumps(reviews))
  out['stages']['audit']=engine.summarize(audit)
  decisions=engine.decode_rows(audit['answer'],engine.Review,ids)
  for t in a:
   i=t['id'];p=proposals[i]['decision'];rev=decisions[i];final=gate(p,rev,refs[i])
   out['rows'].append({'id':i,'expected':t['expected'],'proposal':p,'review':rev['decision'],'reason':rev['reason'],'final':final,'source':r['backend'],'executed_action':False})
  out['metrics']={'proposal':engine.stats(out['rows'],'proposal'),'final':engine.stats(out['rows'],'final')}
  x=out['metrics']['final'];out['status']='GO_LAB' if x['correct']>=35 and x['false_accepts']==0 and x['wrong_known']==0 else 'NO_GO'
 except Exception as e:out.update(status='BLOCKED',error_type=type(e).__name__)
 finally:
  out['ended']=engine.utc();engine.write(d/'report.json',out);engine.write(P/'latest_review.json',out)
 return out
