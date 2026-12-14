import unittest,json,hashlib,datetime
from snapshot import verify
from router import route
class Tests(unittest.TestCase):
 def setUp(self):
  self.now=datetime.datetime(2026,12,13,21,tzinfo=datetime.timezone.utc)
  self.d={'scope':'dsi-synthetic','created':self.now.isoformat(),'records':[{'code':'R1','memory':'synthetic'}]}
 def raw(self):return json.dumps(self.d).encode()
 def check(self,b=None,scope='dsi-synthetic',pin=None,now=None,age=60):
  b=self.raw() if b is None else b
  return verify(b,pin or hashlib.sha256(b).hexdigest(),scope,now or self.now,age)
 def test_good(self):self.assertEqual(self.check().records,(('R1','synthetic'),))
 def test_tamper(self):
  with self.assertRaises(ValueError):self.check(pin='0'*64)
 def test_scope(self):
  with self.assertRaises(ValueError):self.check(scope='other')
 def test_stale(self):
  with self.assertRaises(ValueError):self.check(now=self.now+datetime.timedelta(seconds=61))
 def test_future(self):
  with self.assertRaises(ValueError):self.check(now=self.now-datetime.timedelta(seconds=1))
 def test_naive(self):
  with self.assertRaises(ValueError):self.check(now=self.now.replace(tzinfo=None))
 def test_duplicate_record(self):
  self.d['records']*=2
  with self.assertRaises(ValueError):self.check()
 def test_duplicate_json(self):
  with self.assertRaises(ValueError):self.check(b=b'{"scope":"a","scope":"b"}')
 def test_extra_field(self):
  self.d['records'][0]['execute']=True
  with self.assertRaises(ValueError):self.check()
 def test_verified_fallback(self):
  s=self.check();r=route(dict(s.records),primary_status='UNAVAILABLE',fallback=['R1'],fallback_verified=True)
  self.assertEqual(r.status,'REVIEW_REQUIRED')
 def test_invalid_primary_no_fallback(self):
  s=self.check();r=route(dict(s.records),primary_status='INVALID',fallback=['R1'],fallback_verified=True)
  self.assertEqual(r.status,'INVALID_PRIMARY')
if __name__=='__main__':unittest.main(verbosity=2)
