import json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_independent as C

class TestIndependent(unittest.TestCase):
 def test_all_exact_evidence(self):
  r=C.run()
  self.assertEqual(r['status'],'PASS')
  self.assertEqual(r['exact_unit_worms'],17)
  self.assertEqual(r['pairwise_se2_noncongruent_pairs'],136)
  self.assertEqual([c['leaves'] for c in r['old_all_O2_proofs']],[27,23])
  self.assertEqual(len(r['exact_kkt_witnesses']),3)
 def test_wrong_edge_length_rejected(self):
  w=C.original_worm(); w[-1]=(w[-1][0]+F(1,1000),w[-1][1])
  with self.assertRaises(AssertionError): C.exact_length_and_signature(w)
 def test_bad_chart_partition_rejected(self):
  r=json.loads(__import__('zipfile').ZipFile(C.PARENT).read(C.PREFIX+'CERTIFICATE_RECHECK.json'))
  h=[C.pair(p) for p in r['fbe_r00_ksnap_verification']['hull_vertices_exact']]
  l=r['fbe_r00_ksnap_verification']['leaves'][:]
  l.pop()
  with self.assertRaises(AssertionError): C.check_O2(h,C.original_worm(),l)
 def test_hull_nonconvex_rejected(self):
  h=[(F(0),F(0)),(F(2),F(0)),(F(1),F(1)),(F(2),F(2)),(F(0),F(2))]
  self.assertNotEqual(C.hull(h),h)
 def test_mirrored_signed_turn_distinct(self):
  w=C.original_worm(); mirror=[(x,-y) for x,y in w]
  self.assertNotEqual(C.canonical_signature(w),C.canonical_signature(mirror))
 def test_nonnegative_kkt_required(self):
  h=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))]
  # Only a single point at one corner supplies no balanced positive pressure system.
  with self.assertRaises(AssertionError): C.kkt_pillar(h,[(F(0),F(0))])

if __name__=='__main__':unittest.main()
