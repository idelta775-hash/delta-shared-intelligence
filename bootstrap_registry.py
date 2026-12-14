"""Read-only bootstrap for a new, explicitly configured synthetic datapack."""
import json,uuid
from pathlib import Path
import engine
P=Path(__file__).resolve().parent
def extract(base,calls,trust):
 qs={engine.MARK[k]+' '+engine.QUERIES[k]:k for k in engine.FAMILIES}
 registry={};memory=None;seen=set()
 for i in calls:
  a=i.get('arguments',{});k=qs.get(a.get('query'))
  if not k or k in seen or i.get('server')!='meko_contextcon' or i.get('tool')!='context_search' or i.get('status')!='completed' or i.get('error') or a.get('datapack_id')!=base['datapack_id'] or a.get('conversation_id')!=base['conversation_id'] or a.get('agent_id')!='dsi-diagnostic' or a.get('force_source')!='auto' or a.get('limit')!=3:raise ValueError('Unexpected receipt')
  seen.add(k);r=engine.result(i)['results']
  matches=[h for h in r.get('knowledge_base') or [] if h.get('chunk_text')==trust['documents'][k]]
  if len(matches)!=1:raise ValueError('Exact runbook chunk missing or duplicated: '+k)
  h=matches[0];uuid.UUID(h['document_id']);uuid.UUID(h['id'])
  registry[k]={'document_id':h['document_id'],'chunk_id':h['id'],'sha256':engine.sha(h['chunk_text'])}
  for h in r.get('memory') or []:
   if h.get('memory')==trust['memory'] and h.get('metadata',{}).get('meko_datapack_id')==base['datapack_id'] and h.get('agent_id')=='dsi-auditor':
    uuid.UUID(h['id']);v={'id':h['id'],'sha256':engine.sha(h['memory'])}
    if memory and memory!=v:raise ValueError('Duplicate memory IDs')
    memory=v
 if seen!=set(engine.FAMILIES) or not memory:raise ValueError('Missing approved evidence')
 c=dict(base,registry=registry,memory=memory);engine.verified_sources(c,calls);return c
def main():
 f=P/'local_config.json'
 if f.exists():raise RuntimeError('Existing configuration preserved')
 base=engine.load(P/'bootstrap.local.json')
 for k in ('datapack_id','conversation_id','auditor_conversation_id'):uuid.UUID(base[k])
 d=P/'state'/('bootstrap_'+uuid.uuid4().hex);d.mkdir(parents=True)
 q=[engine.MARK[k]+' '+engine.QUERIES[k] for k in engine.FAMILIES]
 p='Use ONLY meko_contextcon.context_search exactly once per literal query. datapack_id '+base['datapack_id']+', conversation_id '+base['conversation_id']+', agent_id dsi-diagnostic, force_source auto, limit 3. Copy queries verbatim. No writes, no shell, no other tools or retries. Return count. Queries: '+json.dumps(q)
 v=engine.call(base,d,'bootstrap',p,True)
 c=extract(base,v['events'],engine.load(P/'trusted_chunks.json'));engine.write(f,c)
 print('Verified six runbooks and approved DNS memory. Configuration created.')
if __name__=='__main__':main()
