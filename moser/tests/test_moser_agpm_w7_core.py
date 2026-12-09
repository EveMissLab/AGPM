"""W7 exact eight-facet geometry, slack and bounded optimizer tests."""
from __future__ import annotations
import json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w7_core as m
from eml_t2a.agpm import moser_w0_core as w0

class W7CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prior=json.loads((ROOT/'evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
        cls.parent=prior['profiles'][0]['certificate']['best_w5_certificate']
        cls.src=json.loads((ROOT/'examples/agpm_moser_w7_facet_descent_cases.json').read_text(encoding='utf-8'))['cases'][0]
        cls.poly,cls.base,cls.slack=m.slack_ledger(cls.parent)
        cls.trace,cls.steps,cls.final,cls.terminal,cls.area=m.search(cls.src,cls.base,cls.slack)

    def test_01_parent_pinned(self):self.assertEqual(w0.digest(self.parent),m.PARENT_CERT_SHA)
    def test_02_source_pinned(self):self.assertEqual(w0.digest(self.parent['source']),m.PARENT_SOURCE_SHA)
    def test_03_slacks_exact_positive(self):self.assertTrue(all(x>0 and type(x) is F for x in self.slack))
    def test_04_slack_symmetry(self):self.assertEqual(self.slack,self.slack[4:]+self.slack[:4])
    def test_05_original_area(self):self.assertEqual(self.area,F(529834305,134217728))
    def test_06_reference_convex(self):self.assertEqual(w0.polygon_area(self.poly),self.area)
    def test_07_reference_facet_order(self):self.assertEqual(m.supports(self.poly),self.base)
    def test_08_support_centered(self):self.assertEqual(self.base[0],self.base[4]);self.assertEqual(self.base[2],self.base[6])
    def test_09_zero_offsets_exact_reconstruct(self):self.assertEqual(m.polygon_from_offsets(self.base,(0,)*8,8192),self.poly)
    def test_10_zero_shift(self):self.assertEqual(m.center_shift((0,)*8,8192),(F(0),F(0)))
    def test_11_eight_independent_moves_feasible(self):
        for i in range(8):
            s=[0]*8;s[i]=1
            self.assertIsNotNone(m.feasible(s,8192,96,self.slack,self.area,self.base),f'facet {i}')
    def test_12_final_offsets(self):self.assertEqual(self.steps,(56,96,11,46,0,35,0,91))
    def test_13_nonhomothetic(self):self.assertGreater(len(set(self.steps)),2)
    def test_14_exact_final_area(self):self.assertEqual(self.final[0],F(527387769,134217728))
    def test_15_improved(self):self.assertGreater(self.area,self.final[0])
    def test_16_center_shift_nonzero(self):self.assertEqual(self.final[2],(F(-11,16384),F(7,2048)))
    def test_17_final_polygon_valid(self):self.assertEqual(w0.polygon_area(self.final[1]),self.final[0])
    def test_18_all_eight_supports_active(self):
        h=m.supports(self.final[1]);self.assertEqual(h,tuple(b-F(k,8192) for b,k in zip(self.base,self.steps)))
    def test_19_final_slack_inequality(self):
        c=self.final[2]
        for i,n in enumerate(m.NORMALS):
            self.assertLessEqual(F(self.steps[i],8192)+m.dot(n,c),self.slack[i])
    def test_20_stop_local_to_grid(self):self.assertEqual(self.terminal,'NO_FEASIBLE_IMPROVING_UNIT_STEP')
    def test_21_trace_length(self):self.assertEqual(len(self.trace),335)
    def test_22_trace_monotone(self):
        areas=[self.area]+[F(r['area_exact'])for r in self.trace]
        self.assertTrue(all(b<a for a,b in zip(areas,areas[1:])))
    def test_23_trace_each_one_facet(self):
        previous=[0]*8
        for row in self.trace:
            diffs=[b-a for a,b in zip(previous,row['offset_steps'])]
            self.assertEqual(diffs.count(1),1);self.assertEqual(diffs.count(0),7)
            previous=row['offset_steps']
    def test_24_initial_node_not_a_cumulative_claim(self):self.assertEqual(self.src['search_policy'],'GREEDY_EXACT_AREA_EIGHT_FACET_FIXED_W5_POSES')
    def test_25_budgeted_24(self):
        src={**self.src,'max_moves':24,'id':'budgeted'}
        trace,steps,shape,status,area=m.search(src,self.base,self.slack)
        self.assertEqual(len(trace),24);self.assertEqual(status,'BUDGET_EXHAUSTED')
        self.assertLess(shape[0],area);self.assertGreater(shape[0],self.final[0])
    def test_26_noncanonical_source_keys(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'extra':1})
    def test_27_fractional_denominator_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'offset_denominator':8192.0})
    def test_28_wrong_policy_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'search_policy':'free_rotation'})
    def test_29_parent_source_changed_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'parent_source_sha256':'0'*64})
    def test_30_overbudget_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'max_moves':513})
    def test_31_invalid_step_limit_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'max_offset_steps':97})
    def test_32_invalid_facet_count_rejected(self):
        with self.assertRaises(ValueError):m.polygon_from_offsets(self.base,(0,)*7,8192)
    def test_33_illegal_huge_cuts_rejected(self):
        with self.assertRaises(ValueError):m.polygon_from_offsets(self.base,(100000,)*8,8192)
    def test_34_source_name_unicode_rejected(self):
        with self.assertRaises(ValueError):m.parse_source({**self.src,'id':'測試'})
    def test_35_midpoint_asymmetric_evidence(self):
        pts=self.final[1];cen=((max(p[0]for p in pts)+min(p[0]for p in pts))/2,
                                 (max(p[1]for p in pts)+min(p[1]for p in pts))/2)
        self.assertEqual(cen,self.final[2])
    def test_36_reconstructed_area_distinct_from_uniform_scale(self):
        self.assertNotEqual(self.steps[0],self.steps[4]);self.assertNotEqual(self.steps[2],self.steps[6])
    def test_37_forbidden_negative_offset(self):
        self.assertIsNone(m.feasible([-1]+[0]*7,8192,96,self.slack,self.area,self.base))
    def test_38_slack_is_untrusted_if_parent_mutated(self):
        modified=json.loads(json.dumps(self.parent));modified['source']['id']='other'
        with self.assertRaises(ValueError):m.slack_ledger(modified)

if __name__=='__main__':unittest.main()
