"""Direct MCP SDK (2.2.0) read client; no LLM in retrieval. Cloud key entered by operator, never persisted."""
import asyncio, contextlib, getpass, json, time, uuid
from pathlib import Path
import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
CLOUD='https://mcp.mekodata.ai/mcp'
LOCAL='http://127.0.0.1:17779/mcp'
def unwrap(r):
 d=r.model_dump(by_alias=True,exclude_none=True)
 if d.get('isError'):raise RuntimeError('MCP tool rejected request')
 s=d.get('structuredContent')
 if isinstance(s,dict) and 'result' in s:s=s['result']
 if s is None:s=next((x.get('text') for x in d.get('content',[]) if x.get('type')=='text'),None)
 if isinstance(s,str):s=json.loads(s)
 if not isinstance(s,dict) or 'error' in s:raise RuntimeError('Unexpected tool result')
 return s
@contextlib.asynccontextmanager
async def connect(url,key):
 if url not in (CLOUD,LOCAL):raise ValueError('Endpoint not allowlisted')
 if not key or '\n' in key or '\r' in key:raise ValueError('Invalid credential')
 async with httpx2.AsyncClient(headers={'Authorization':'Bearer '+key,'User-Agent':'meko-mcp-installer/1.0'},timeout=25,follow_redirects=False,trust_env=False) as http:
  async with streamable_http_client(url,http_client=http,terminate_on_close=False) as (read,write):
   async with ClientSession(read,write,read_timeout_seconds=25) as s:
    await s.initialize()
    yield s
async def read_context(s,pack,conversation,query,source='auto',agent='dsi-diagnostic'):
 uuid.UUID(pack);uuid.UUID(conversation)
 if source not in ('auto','memory','knowledge_base') or agent!='dsi-diagnostic' or not query or len(query)>600:raise ValueError('Request not permitted')
 args={'datapack_id':pack,'conversation_id':conversation,'query':query,'force_source':source,'limit':5,'agent_id':agent}
 t=time.perf_counter(); r=unwrap(await s.call_tool('context_search',args))
 return r,round((time.perf_counter()-t)*1000,3)
async def cloud_smoke():
 p=Path(__file__).resolve().parent.parent/'v23'/'local_config.json'
 c=json.loads(p.read_text(encoding='utf8'))
 key=getpass.getpass('Meko Cloud API key (never printed or saved): ').strip()
 if not key.startswith('mko_tkn_'):raise ValueError('Wrong key format')
 async with connect(CLOUD,key) as s:
  r,ms=await read_context(s,c['datapack_id'],c['conversation_id'],'DSI-V23-POWER-LEARN-001 virtual power supply zero volts known-good replacement restored startup','memory')
  l=json.loads((p.parent/'learning_state.json').read_text())
  import hashlib
  hits=[h for h in r['results'].get('memory') or [] if h.get('id')==l['memory_id'] and hashlib.sha256(h.get('memory','').encode()).hexdigest()==l['memory_sha256'] and h.get('metadata',{}).get('meko_datapack_id')==c['datapack_id'] and h.get('agent_id')=='dsi-auditor']
  report={'status':'PASS' if len(hits)==1 else 'NO_GO','source_verified':len(hits)==1,'retrieval_ms':ms,'llm_calls':0,'llm_tokens_for_retrieval':0,'scope':'one direct live read; no inference or comparative total cost'}
  (Path(__file__).parent/'cloud_smoke_receipt.json').write_text(json.dumps(report,indent=2))
  print(json.dumps(report))
if __name__=='__main__':
 try:asyncio.run(cloud_smoke())
 except Exception as e:print('CLOUD_NOT_VALIDATED:',type(e).__name__);raise SystemExit(1)
