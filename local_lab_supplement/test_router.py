import unittest
from router import route
class TestPolicy(unittest.TestCase):
 def setUp(self):self.c={str(i):'synthetic evidence '+str(i) for i in range(36)}
 def test_primary(self):self.assertEqual(route(self.c,primary_status='OK',primary=['2','1']).candidates,('2','1'))
 def test_limit(self):self.assertEqual(route(self.c,primary_status='OK',primary=['2','1'],limit=1).candidates,('2',))
 def test_empty(self):self.assertEqual(route(self.c,primary_status='OK',fallback=['1'],fallback_verified=True).status,'NO_EVIDENCE')
 def test_invalid(self):self.assertEqual(route(self.c,primary_status='INVALID',fallback=['1'],fallback_verified=True).status,'INVALID_PRIMARY')
 def test_foreign(self):self.assertEqual(route(self.c,primary_status='OK',primary=['x']).status,'INVALID_PRIMARY')
 def test_duplicate(self):self.assertEqual(route(self.c,primary_status='OK',primary=['1','1']).status,'INVALID_PRIMARY')
 def test_fallback(self):self.assertEqual(route(self.c,primary_status='UNAVAILABLE',fallback=['1'],fallback_verified=True).source,'fts_snapshot')
 def test_unverified(self):self.assertEqual(route(self.c,primary_status='UNAVAILABLE',fallback=['1']).status,'FALLBACK_UNVERIFIED')
 def test_bad_fallback(self):self.assertEqual(route(self.c,primary_status='UNAVAILABLE',fallback=['x'],fallback_verified=True).status,'INVALID_FALLBACK')
 def test_small(self):self.assertEqual(route({'1':'a','2':'b'},primary_status='OK',primary=['1']).source,'verified_catalog')
 def test_small_invalid(self):self.assertEqual(route({'1':'a'},primary_status='INVALID').status,'INVALID_PRIMARY')
 def test_bad_limit(self):self.assertEqual(route(self.c,primary_status='OK',limit=0).status,'INVALID_POLICY')
 def test_bad_catalog(self):self.assertEqual(route({},primary_status='OK').status,'INVALID_CATALOG')
 def test_bad_status(self):self.assertEqual(route(self.c,primary_status='UNKNOWN').status,'INVALID_PRIMARY')
if __name__=='__main__':unittest.main(verbosity=2)
