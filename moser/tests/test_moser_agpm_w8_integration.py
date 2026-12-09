"""W8 full integration with pinned W7 and authentic W5+AGPM-M1 checker.

Each mutation must be rejected. No output is called a global Moser optimum.
"""
from __future__ import annotations
from pathlib import Path
import copy,json,unittest,inspect
from fractions import Fraction as F
from eml_t2a.agpm import moser_w8_prover as w8p,moser_w8_checker as w8c
from eml_t2a.agpm import moser_w0_core as w0
ROOT=Path(__file__).resolve().parents[1]

class TestW8Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent=json.loads((ROOT/'evidence/AGPM_MOSER_W7_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
        assert w0.digest(parent)==w8c.PARENT_REFERENCE_SHA
        cls.main=parent['profiles'][0]['certificate']
        src=json.loads((ROOT/'examples/agpm_moser_w8_normal_tilt_cases.json').read_text(encoding='utf-8'))
        cls.full=w8p.issue(src['cases'][0],cls.main)
        cls.budget=w8p.issue(src['cases'][1],cls.main)

    def reject(self,change):
        r=copy.deepcopy(self.full);change(r)
        self.assertFalse(w8c.verify(r).accepted)

    def test_parent_sha(self):self.assertEqual(w0.digest(self.main),w8c.PARENT_MAIN_SHA)
    def test_checker_independence(self):
        text=inspect.getsource(w8c)
        self.assertNotIn('import moser_w8_core',text)
        self.assertNotIn('import moser_w8_prover',text)
    def test_full_certificate_accepted(self):self.assertTrue(w8c.verify(self.full).accepted)
    def test_budget_certificate_accepted(self):self.assertTrue(w8c.verify(self.budget).accepted)
    def test_full_status(self):self.assertEqual(self.full['outcome'],'CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP')
    def test_budget_status(self):self.assertEqual(self.budget['outcome'],'CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT')
    def test_full_path_count(self):self.assertEqual(len(self.full['optimized_w5_certificate']['placements']),1089)
    def test_m1_count(self):self.assertEqual(self.full['optimized_w5_certificate']['agpm_m1_midpoint_witness_count'],79)
    def test_se2_only(self):self.assertTrue(self.full['optimized_w5_certificate']['se2_cover_certified_subject_to_bridge'])
    def test_fixed_w7_area(self):self.assertEqual(self.full['base_area_exact'],'527387769/134217728')
    def test_recomputed_new_area(self):self.assertEqual(self.full['new_area_exact'],'141569446204936791/36028792187125760')
    def test_exact_delta(self):self.assertEqual(F(self.full['area_reduction_exact']),F(self.full['base_area_exact'])-F(self.full['new_area_exact']))
    def test_positive_reduction(self):self.assertGreater(F(self.full['area_reduction_exact']),0)
    def test_no_global_claim(self):self.assertIs(self.full['global_moser_optimum_proved'],False)
    def test_no_continuous_optimum_claim(self):self.assertIs(self.full['continuous_direction_local_optimum_proved'],False)
    def test_no_competitive_claim(self):self.assertIs(self.full['new_competitive_moser_bound_proved'],False)
    def test_parent_tamper(self):self.reject(lambda r:r['parent_w7_main_certificate'].update({'outcome':'FAKE'}))
    def test_parent_hash_tamper(self):self.reject(lambda r:r.update({'parent_w7_main_certificate_sha256':'0'*64}))
    def test_source_tamper(self):self.reject(lambda r:r['source'].update({'max_moves':8}))
    def test_source_hash_tamper(self):self.reject(lambda r:r.update({'source_sha256':'0'*64}))
    def test_normal_tamper(self):self.reject(lambda r:r['tilted_normals_exact'][1].__setitem__(0,'3'))
    def test_facet_rhs_tamper(self):self.reject(lambda r:r['fixed_support_rhs_exact'].__setitem__(1,'0'))
    def test_bbox_tamper(self):self.reject(lambda r:r['w6_bounding_abs_exact'].__setitem__(0,'0'))
    def test_slack_tamper(self):self.reject(lambda r:r['certified_w6_slack_exact'].__setitem__(1,'0'))
    def test_polygon_tamper(self):self.reject(lambda r:r['new_container_polygon'][0].__setitem__(0,'0'))
    def test_bbox_center_tamper(self):self.reject(lambda r:r['bbox_center_exact'].__setitem__(0,'0'))
    def test_residual_tamper(self):self.reject(lambda r:r['exact_facet_residuals'].__setitem__(1,'0'))
    def test_area_tamper(self):self.reject(lambda r:r.update({'new_area_exact':'1'}))
    def test_area_fraction_tamper(self):self.reject(lambda r:r.update({'area_reduction_fraction':'1/2'}))
    def test_trace_tamper(self):self.reject(lambda r:r['search_trace'][0].update({'direction':-1}))
    def test_terminal_tamper(self):self.reject(lambda r:r.update({'search_terminal_reason':'GLOBAL_OPTIMUM'}))
    def test_steps_tamper(self):self.reject(lambda r:r['chosen_signed_tilt_steps'].__setitem__(1,11))
    def test_w5_source_tamper(self):self.reject(lambda r:r['optimized_w5_certificate']['source']['container_polygon'][0].__setitem__(0,'0'))
    def test_w5_midpoint_tamper(self):self.reject(lambda r:r['optimized_w5_certificate']['m1_midpoint_witnesses'][0]['m1_witness']['witness'].__setitem__(0,'0'))
    def test_status_escalation(self):self.reject(lambda r:r.update({'global_moser_optimum_proved':True}))
    def test_fake_lean(self):self.reject(lambda r:r.update({'lean_machine_checked':True}))
    def test_fake_se2(self):self.reject(lambda r:r.update({'se2_cover_certified_subject_to_w3_bridge':False}))
    def test_fake_continuous_optimum(self):self.reject(lambda r:r.update({'continuous_direction_local_optimum_proved':True}))

if __name__=='__main__':unittest.main()
