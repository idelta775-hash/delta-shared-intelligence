"""V31 read-only route. Fail closed on unverifiable source, never silent fallback on auth failure."""
import json,sqlite3,datetime,socket,re,os,urllib.request
from pathlib import Path
from router import route
from snapshot import verify
P=Path(__file__).resolve().parent
def read_json(p):return json.loads(p.read_text(encoding='utf8'))
def pinned_snapshot():
 c=read_json(P/'retrieval_config.json')
 return verify((P/'fallback_snapshot.json').read_bytes(),c['snapshot_sha256'],c['scope'],datetime.datetime.now(datetime.timezone.utc),86400)
def fts(catalog,q):
 db=sqlite3.connect(':memory:')
 try:
  db.execute("CREATE VIRTUAL TABLE records USING fts5(code UNINDEXED, memory, tokenize='porter unicode61')")
  db.executemany('INSERT INTO records VALUES(?,?)',catalog.items())
  words=list(dict.fromkeys(re.findall(r'[a-z0-9]+',q.lower())))
  words=[w for w in words if len(w)>2 and w not in {'the','and','but','with','for','has','was','are','not','this','been'}]
  expr=' OR '.join('"'+w+'"' for w in words)
  return [r[0] for r in db.execute('SELECT code FROM records WHERE records MATCH ? ORDER BY bm25(records) LIMIT 5',(expr,))] if expr else []
 finally:db.close()
def down():
 try:
  with socket.create_connection(('127.0.0.1',17779),timeout=3):return False
 except ConnectionRefusedError:return True
def primary():
 nonce=os.environ.get('DSI_LAB_NONCE','')
 if len(nonce)<32:raise ValueError('Sidecar not configured')
 req=urllib.request.Request('http://127.0.0.1:18784/retrieve',data=b'',headers={'X-DSI-Lab':nonce},method='POST')
 # Do not use system proxies or follow redirects.
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a,**kw):return None
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 with opener.open(req,timeout=50) as x:
  return json.loads(x.read(100000))
def retrieve():
 def blocked(reason):return {'status':'BLOCKED','reason':reason,'rows':[],'executed_actions':0}
 try:
  tickets=read_json(P/'fixtures.json');snap=pinned_snapshot();catalog=dict(snap.records)
  if down():
   # For at most six trusted records, never drop one merely to enforce top-five retrieval.
   # This is an exhaustive candidate set, not a verified diagnosis.
   if len(catalog)<=6:
    return {'status':'REVIEW_ONLY','backend':'verified_catalog_fallback','rows':[{'id':x['id'],'source':'verified_catalog_fallback','candidates':list(catalog),'status':'REVIEW_REQUIRED'} for x in tickets],'executed_actions':0}
   rows=[]
   for x in tickets:
    s=route(catalog,primary_status='UNAVAILABLE',fallback=fts(catalog,x['ticket']),fallback_verified=True,small_limit=0)
    rows.append({'id':x['id'],'source':s.source,'candidates':list(s.candidates),'status':s.status})
   return {'status':'REVIEW_ONLY','backend':'fts_snapshot','rows':rows,'executed_actions':0}
  try:r=primary()
  except Exception:return blocked('PRIMARY_INVALID_OR_FAILED')
  if r.get('status')!='OK' or [x['id'] for x in r['rows']]!=[x['id'] for x in tickets]:return blocked('PRIMARY_RECEIPT_INVALID')
  rows=[]
  for x in r['rows']:
   s=route(catalog,primary_status='OK',primary=x['candidates'],small_limit=0)
   if s.status.startswith('INVALID'):return blocked('PRIMARY_CANDIDATES_INVALID')
   rows.append({'id':x['id'],'source':s.source,'candidates':list(s.candidates),'status':s.status,'ms':x['ms']})
  return {'status':'REVIEW_ONLY','backend':'meko_local','rows':rows,'executed_actions':0}
 except Exception:return blocked('INTEGRITY_OR_TRANSPORT_FAILURE')
