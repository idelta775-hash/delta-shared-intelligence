import unittest
from unittest.mock import patch
import retrieval_runtime as r
class Tests(unittest.TestCase):
 def test_snapshot(self):self.assertEqual(len(r.pinned_snapshot().records),6)
 def test_unavailable(self):
  with patch.object(r,'down',return_value=True):
   a=r.retrieve();self.assertEqual(a['backend'],'verified_catalog_fallback');self.assertEqual(len(a['rows']),36);self.assertEqual(a['executed_actions'],0)
 def test_invalid_snapshot(self):
  with patch.object(r,'pinned_snapshot',side_effect=ValueError):self.assertEqual(r.retrieve()['status'],'BLOCKED')
 def test_invalid_service(self):
  with patch.object(r,'down',return_value=False),patch.object(r,'primary',side_effect=ValueError):self.assertEqual(r.retrieve()['reason'],'PRIMARY_INVALID_OR_FAILED')
 def test_invalid_receipt(self):
  with patch.object(r,'down',return_value=False),patch.object(r,'primary',return_value={'status':'OK','rows':[]}):self.assertEqual(r.retrieve()['reason'],'PRIMARY_RECEIPT_INVALID')
 def test_timeout(self):
  with patch.object(r,'down',return_value=False),patch.object(r,'primary',side_effect=TimeoutError):self.assertEqual(r.retrieve()['status'],'BLOCKED')
 def test_fts_empty(self):self.assertEqual(r.fts({'X':'synthetic record'},'the and'),[])

 def test_small_catalog_full_coverage(self):
  with patch.object(r,'down',return_value=True):
   a=r.retrieve(); self.assertTrue(all(len(x['candidates'])==6 and x['status']=='REVIEW_REQUIRED' for x in a['rows']))
 def test_large_catalog_still_fts(self):
  from types import SimpleNamespace
  with patch.object(r,'down',return_value=True),patch.object(r,'pinned_snapshot',return_value=SimpleNamespace(records=tuple((str(i),'synthetic evidence') for i in range(8)))):
   self.assertEqual(r.retrieve()['backend'],'fts_snapshot')
