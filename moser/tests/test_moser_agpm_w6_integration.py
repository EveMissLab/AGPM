"""End-to-end W6 issue, independent W5/M1 replay, adversarial promotions."""
from __future__ import annotations
import copy,json,unittest
from fractions import Fraction as F
from pathlib import Path
from eml_t2a.agpm.moser_w6_prover import issue
from eml_t2a.agpm.moser_w6_checker import verify
ROOT=Path(__file__).resolve().parents[1]

class W6IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=json.loads((ROOT/'examples/agpm_moser_w6_homothetic_cases.json').read_text())['cases']
        cls.main=issue(cls.sources[0]);cls.short=issue(cls.sources[1])
        cls.accepted_main=verify(cls.main);cls.accepted_short=verify(cls.short)
    def altered(self,attr,val,profile=None):
        o=copy.deepcopy(self.main if profile is None else profile)
        o[attr]=val
        return o
    def reject(self,rec):self.assertFalse(verify(rec).accepted)
    def test_01_full_accept(self):self.assertTrue(self.accepted_main.accepted)
    def test_02_short_accept(self):self.assertTrue(self.accepted_short.accepted)
    def test_03_full_status(self):self.assertIn('DYADIC_THRESHOLD',self.accepted_main.verdict)
    def test_04_budget_status(self):self.assertIn('GRID_INCOMPLETE',self.accepted_short.verdict)
    def test_05_nested_w5_complete(self):self.assertEqual(self.main['best_w5_certificate']['dictionary']['total_paths'],1089)
    def test_06_nested_w5_se2(self):self.assertTrue(self.main['best_w5_certificate']['se2_cover_certified_subject_to_bridge'])
    def test_07_improvement(self):self.assertLess(F(self.main['best_area_exact']),F(self.main['baseline_area_exact']))
    def test_08_m1_witnesses_present(self):self.assertGreater(self.main['best_w5_certificate']['agpm_m1_midpoint_witness_count'],0)
    def test_09_bad_area(self):self.reject(self.altered('best_area_exact','1/100'))
    def test_10_fake_optimum(self):self.reject(self.altered('all_geometries_proved_optimal',True))
    def test_11_fake_competition(self):self.reject(self.altered('new_competitive_moser_bound_proved',True))
    def test_12_fake_counterexample(self):self.reject(self.altered('finite_catalog_failure_is_moser_counterexample',True))
    def test_13_false_lean(self):self.reject(self.altered('lean_machine_checked',True))
    def test_14_bad_fingerprint(self):self.reject(self.altered('source_sha256','0'*64))
    def test_15_bad_last_lower(self):self.reject(self.altered('final_failing_numerator',992))
    def test_16_budget_promotion(self):self.reject(self.altered('dyadic_threshold_located',True,self.short))
    def test_17_fake_discrete_gate(self):self.reject(self.altered('outcome','CERTIFIED_FIXED_CATALOG_DYADIC_THRESHOLD',self.short))
    def test_18_bad_trace(self):
        o=copy.deepcopy(self.main);o['bisection_trials'][0]['catalog_complete']=not o['bisection_trials'][0]['catalog_complete'];self.reject(o)
    def test_19_bad_gap_index(self):
        o=copy.deepcopy(self.main);o['bracket_lower']['first_catalog_gap_path']=1;self.reject(o)
    def test_20_w5_forged_cover(self):
        o=copy.deepcopy(self.main);o['best_w5_certificate']['dictionary']['total_paths']=1088;self.reject(o)
    def test_21_w5_forged_placement(self):
        o=copy.deepcopy(self.main);o['best_w5_certificate']['placements'][0]['translation'][0]='100';self.reject(o)
    def test_22_bad_nested_source(self):
        o=copy.deepcopy(self.main);o['best_w5_certificate']['source']['container_polygon'][0][0]='-2';self.reject(o)
    def test_23_extra_field(self):
        o=copy.deepcopy(self.main);o['new_theorem']=True;self.reject(o)
    def test_24_reflection_forgery(self):
        o=copy.deepcopy(self.main);o['best_w5_certificate']['se2_cover_certified_subject_to_bridge']=False;self.reject(o)
    def test_25_source_changed(self):
        o=copy.deepcopy(self.main);o['source']['base_w5_source']['angle_cells'][0]['handedness']=-1;self.reject(o)

if __name__=='__main__':unittest.main()
