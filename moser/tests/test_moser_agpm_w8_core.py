"""W8 proof-domain geometry checks: exact fractions, convexity, tilt and slack."""
from __future__ import annotations
import json
import unittest
from pathlib import Path
from fractions import Fraction as F
from eml_t2a.agpm import moser_w8_core as w8, moser_w0_core as w0

ROOT=Path(__file__).resolve().parents[1]
PARENT=json.loads((ROOT/'evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))['profiles'][0]['certificate']
EXAMPLES=json.loads((ROOT/'examples/agpm_moser_w8_normal_tilt_cases.json').read_text(encoding='utf-8'))['cases']

class TestW8ExactCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args=w8.parent_inputs(PARENT)
        cls.source=EXAMPLES[0]
        cls.full=w8.search(cls.source,PARENT)

    def test_parent_pinned_main_sha(self):self.assertEqual(w0.digest(PARENT),w8.PARENT_MAIN_SHA)
    def test_source_policy(self):self.assertEqual(w8.parse_source(self.source),(32768,64,48))
    def test_base_area(self):self.assertEqual(self.full['initial_area'],F(527387769,134217728))
    def test_full_new_area(self):self.assertEqual(self.full['final'][0],F(141569446204936791,36028792187125760))
    def test_improvement_strict(self):self.assertGreater(self.full['initial_area'],self.full['final'][0])
    def test_twelve_moves(self):self.assertEqual(len(self.full['trace']),12)
    def test_tilt_not_scale(self):self.assertEqual(self.full['counts'],(0,12,0,0,0,0,0,0))
    def test_grid_terminal(self):self.assertEqual(self.full['terminal'],'NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR')
    def test_base_normals(self):self.assertEqual(w8.normals_of((0,)*8,32768),w8.NORMALS)
    def test_single_facet_perturbation(self):
        n=w8.normals_of((0,1,0,0,0,0,0,0),32768)
        self.assertEqual(n[1],(F(1)+F(1,32768),F(-1)+F(1,32768)))
    def test_new_normal_rational(self):
        self.assertTrue(all(type(a) is F and type(b) is F for a,b in w8.normals_of(self.full['counts'],32768)))
    def test_polygon_stays_strictly_convex(self):
        polygon=self.full['final'][1]
        self.assertEqual(w0.polygon([[str(x),str(y)] for x,y in polygon]),polygon)
    def test_all_facet_margins_positive(self):self.assertTrue(all(x>=0 for x in self.full['final'][3]))
    def test_four_supported_area_values(self):
        b,slack,h,poly,bounds=self.args
        for i in range(4):
            c=[0]*8;c[1]=i
            rec=w8.trial(c,32768,48,b,slack,h,bounds,self.full['initial_area'])
            self.assertIsNotNone(rec)
            self.assertLessEqual(rec[0],self.full['initial_area'])
    def test_midpoint_center_exact(self):
        p=self.full['final'][1];c=self.full['final'][2]
        self.assertEqual(c,((max(x for x,y in p)+min(x for x,y in p))/2,
                            (max(y for x,y in p)+min(y for x,y in p))/2))
    def test_fixed_support_rhs(self):
        b,slack,h,poly,bounds=self.args
        self.assertEqual(h,tuple(v-F(k,8192) for v,k in zip(b,PARENT['chosen_offset_steps'])))
    def test_w6_bbox_rational(self):self.assertEqual(self.args[-1],(F(18389,16384),F(14413,16384)))
    def test_parent_octagon_match(self):
        b,slack,h,poly,bounds=self.args
        self.assertEqual(w8.polygon_from_tilts(h,(0,)*8,32768),poly)
    def test_slack_inherited(self):self.assertEqual(len(self.args[1]),8)
    def test_area_progress_monotone(self):
        values=[F(r['area_exact']) for r in self.full['trace']]
        self.assertTrue(all(a>b for a,b in zip([self.full['initial_area']]+values[:-1],values)))
    def test_final_not_globally_optimal(self):self.assertNotEqual(self.full['terminal'],'GLOBAL_OPTIMUM')
    def test_budget_profile(self):
        r=w8.search(EXAMPLES[1],PARENT)
        self.assertEqual(len(r['trace']),4)
        self.assertEqual(r['terminal'],'BUDGET_EXHAUSTED')
    def test_invalid_source_denominator(self):
        bad=dict(self.source);bad['tilt_denominator']=32767
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_invalid_source_parent_sha(self):
        bad=dict(self.source);bad['parent_w7_replay_sha256']='0'*64
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_invalid_source_bool_move(self):
        bad=dict(self.source);bad['max_moves']=True
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_invalid_source_large_budget(self):
        bad=dict(self.source);bad['max_moves']=129
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_invalid_source_extra_field(self):
        bad=dict(self.source);bad['status']='CLAIMED'
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_invalid_source_name(self):
        bad=dict(self.source);bad['id']='../../unsafe'
        with self.assertRaises(ValueError):w8.parse_source(bad)
    def test_nonnumeric_tilt_rejected(self):
        with self.assertRaises(ValueError):w8.normals_of((None,)*8,32768)
    def test_wrong_vector_length_rejected(self):
        with self.assertRaises(ValueError):w8.normals_of((0,)*7,32768)
    def test_all_out_of_budget_returns_none(self):
        b,slack,h,poly,bounds=self.args
        self.assertIsNone(w8.trial([49]+[0]*7,32768,48,b,slack,h,bounds,self.full['initial_area']))
    def test_nonconvex_tilt_rejected(self):
        b,slack,h,poly,bounds=self.args
        with self.assertRaises(ValueError):w8.polygon_from_tilts(h,[0,-32768,0,0,0,0,0,0],32768)
    def test_facet_critical_event_rejected(self):
        b,slack,h,poly,bounds=self.args
        self.assertIsNone(w8.trial([0,999,0,0,0,0,0,0],32768,48,b,slack,h,bounds,self.full['initial_area']))
    def test_no_float_in_finished_polygon(self):
        self.assertTrue(all(type(v) is F for p in self.full['final'][1] for v in p))
    def test_exact_phase_uses_integer_steps(self):
        self.assertTrue(all(type(r['direction']) is int and r['direction'] in (-1,1) for r in self.full['trace']))

if __name__=='__main__':unittest.main()
