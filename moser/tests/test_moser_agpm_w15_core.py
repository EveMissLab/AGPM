"""Exact W15 source-projection and bounded shape/quantifier mathematics."""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction as F
import unittest,sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w15_core as p,moser_w15_checker as c,moser_w14_checker as w14,moser_w10_core as w10

class JointCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths=w10.dictionary()
        cls.parent=json.loads((ROOT/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json').read_text('utf8'))['profiles'][0]['certificate']

    def test_000_exact_parent_hash(self):
        self.assertEqual(w14.sha(self.parent),p.PARENT_MAIN_SHA)
    def test_001_parent_cardinality(self):
        self.assertEqual(len(self.parent['retained_indices']),725)
    def test_002_full_dictionary_cardinality(self):
        self.assertEqual(len(self.paths),1089)
    def test_003_dual_bound(self):
        self.assertEqual(p.THRESHOLD,F(5,16))
    def test_004_minimizer_at_zero(self):
        self.assertEqual(p.coordinate_min(F(0),F(0)),0)
    def test_005_minimizer_different_coordinates(self):
        self.assertEqual(p.coordinate_min(F(-1,2),F(-1)),c.independent_axis_min(F(-1,2),F(-1)))
    def test_006_joint_relaxes_true_source(self):
        self.assertLessEqual(p.dual_min(((F(0),F(0)),(F(0),F(0)),(F(0),F(0)))),p.THRESHOLD)
    def test_007_all_new_exclusions_are_strict(self):
        additional,kept=p.partition(self.paths,self.parent)
        self.assertEqual(len(additional),48)
        self.assertTrue(all(F(z['dual_minimum_exact'])>p.THRESHOLD for z in additional))
    def test_008_remaining_cardinality(self):
        additional,kept=p.partition(self.paths,self.parent)
        self.assertEqual(len(kept),677)
        self.assertEqual(len(additional)+len(kept),725)
    def test_009_no_prior_pruned_reclassified(self):
        additional,_=p.partition(self.paths,self.parent)
        prior={r['path_index'] for r in self.parent['excluded_paths']}
        self.assertTrue(prior.isdisjoint(z['path_index'] for z in additional))
    def test_010_exact_area_improvement(self):
        _,old=w10.polygon(2048);_,new=w10.polygon(2190)
        self.assertGreater(old,new)
        self.assertEqual(str(new),'103114548886277081952852569/28134997093449142307389440')
    def test_011_next_shape_not_claimed_optimal(self):
        with self.assertRaises(ValueError):w10.polygon(2191)
    def test_012_discard_only_integer_accepted_budgets(self):
        with self.assertRaises(ValueError):p.solve(self.parent,True)
    def test_013_independence_from_producer_for_minimum(self):
        for k in (0,49,50,73,100,127,300,500,800):
            self.assertEqual(p.dual_min(self.paths[k]),c.independent_dual_min(self.paths[k]))

# Pin examples individually to prevent a future implementation from weakening
# the jointly-unliftable status without tripping a named regression test.
for idx in (49,50,57,73,85,91,127,140,147,159,200,201,215,235,242,254,342,358):
    def fn(self,idx=idx):
        self.assertGreater(c.independent_dual_min(self.paths[idx]),F(5,16))
        # Pairwise W14 filter must NOT already remove this sample.
        self.assertIsNone(next((x for x in self.parent['excluded_paths'] if x['path_index']==idx),None))
    setattr(JointCoreTests,f'test_100_new_exclusion_{idx}',fn)

if __name__=='__main__':unittest.main()
