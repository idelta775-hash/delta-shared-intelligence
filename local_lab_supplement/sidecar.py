"""Local synthetic read-only MCP worker, started outside ASGI."""
import asyncio,json,subprocess,sys,os,hmac
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v25'))
from direct_mcp import connect,read_context,LOCAL
def load(p):return json.loads(p.read_text(encoding='utf8'))
c=load(P/'retrieval_config.json');r=load(P/'local_registry.json');tickets=load(P/'fixtures.json')
async def work():
 rows=[]
 async with connect(LOCAL,key) as s:
  for t in tickets:
   x,ms=await read_context(s,r['pack'],r['conversation'],t['ticket'],'memory')
   hits=x['results'].get('memory') or [];codes=[]
   for h in hits:
    v=r['registry'].get(h.get('id'))
    if not v or h.get('memory')!=v['memory']:raise ValueError('Untrusted source record')
    if v['key'] not in codes:codes.append(v['key'])
   rows.append({'id':t['id'],'candidates':codes,'ms':ms})
 return {'status':'OK','rows':rows}
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,status,body):
  data=json.dumps(body).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def authorized(self):return hmac.compare_digest(self.headers.get('X-DSI-Lab',''),nonce)
 def do_GET(self):
  if self.path=='/health' and self.authorized():self.send(200,{'status':'ready'})
  else:self.send(403,{'status':'BLOCKED'})
 def do_POST(self):
  if self.path!='/retrieve' or not self.authorized() or self.headers.get('Content-Length','0')!='0':
   self.send(403,{'status':'BLOCKED'});return
  try:self.send(200,asyncio.run(asyncio.wait_for(work(),timeout=40)))
  except Exception as e:
   print('MCP_FAILURE '+type(e).__name__,flush=True)
   self.send(503,{'status':'BLOCKED'})
if __name__=='__main__':
 nonce=os.environ['DSI_LAB_NONCE'];assert len(nonce)>=32
 # Only ephemeral local lab credential, never written or printed.
 print('SDK_IMPORT_OK',flush=True)
 key=subprocess.check_output(['wsl','-d','Ubuntu','--',c['binary'],'token','--data-dir',c['data']],stdin=subprocess.DEVNULL,text=True,encoding='utf8',stderr=subprocess.PIPE,timeout=35).strip()
 assert key;print('LOCAL_AUTH_READY',flush=True)
 with HTTPServer(('127.0.0.1',18784),Handler) as http:
  print('SIDECAR_READY',flush=True);http.serve_forever()
