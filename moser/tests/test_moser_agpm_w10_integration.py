"""Independent full-receipt replay and aggressive mutation rejection tests."""
from __future__ import annotations
import copy,json
from fractions import Fraction as F
from unittest import TestCase
from eml_t2a.agpm.moser_w10_prover import issue
from eml_t2a.agpm.moser_w10_checker import verify,Verification
from eml_t2a.agpm import moser_w10_core as c

SOURCE={'id':'complete_32_subcell_uniform_erosion',
        'parent_w9_replay_sha256':c.PARENT_SHA,
        'angle_subdivision_factor':8,'uniform_support_erosion_denominator':65536,
        'uniform_support_erosion_steps':57,'max_paths':1089,
        'probe_next_grid_step':True,
        'search_policy':'EXACT_EIGHT_WAY_CAYLEY_REFINEMENT_FIRST_FEASIBLE_RATIONAL_TRANSLATION'}

class TestW10Integration(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main=issue(SOURCE)
        cls.budget=issue({**SOURCE,'id':'budget_40_refined_angular_prefix','max_paths':40,'probe_next_grid_step':False})
    def test_01_main_accepted(self):self.assertTrue(verify(self.main).accepted)
    def test_02_budget_accepted(self):self.assertTrue(verify(self.budget).accepted)
    def test_03_main_full(self):self.assertTrue(self.main['dictionary_exhausted'])
    def test_04_budget_not_full(self):self.assertFalse(self.budget['dictionary_exhausted'])
    def test_05_main_grid_threshold(self):self.assertEqual(self.main['next_erosion_probe']['first_catalog_gap_path_index'],5)
    def test_06_budget_no_gap(self):self.assertIsNone(self.budget['next_erosion_probe'])
    def test_07_all_se2(self):self.assertEqual(self.main['orientation_group'],'SE2')
    def test_08_no_global_claim(self):self.assertFalse(self.main['global_moser_optimum_proved'])
    def test_09_not_competitive(self):self.assertFalse(self.main['competitive_new_moser_bound_proved'])
    def test_10_no_lean_claim(self):self.assertFalse(self.main['lean_machine_checked'])

    def rejects(self,mutate):
        data=copy.deepcopy(self.main)
        mutate(data)
        v=verify(data)
        self.assertFalse(v.accepted,repr(v))
        self.assertEqual(v.verdict,'REJECTED')

    def test_11_reject_extra_schema_field(self):self.rejects(lambda d:d.__setitem__('fake',True))
    def test_12_reject_wrong_schema(self):self.rejects(lambda d:d.__setitem__('schema','agpm-moser-w9'))
    def test_13_reject_parent_sha(self):self.rejects(lambda d:d.__setitem__('parent_w9_replay_sha256','0'*64))
    def test_14_reject_changed_source(self):self.rejects(lambda d:d['source'].__setitem__('uniform_support_erosion_steps',58))
    def test_15_reject_source_digest(self):self.rejects(lambda d:d.__setitem__('source_sha256','0'*64))
    def test_16_reject_mixed_orientation(self):self.rejects(lambda d:d.__setitem__('orientation_group','E2'))
    def test_17_reject_trig_catalog_gap(self):
        self.rejects(lambda d:d['refined_angular_cells'][0].__setitem__(0,'7/8'))
    def test_18_reject_missing_subcell(self):self.rejects(lambda d:d['refined_angular_cells'].pop())
    def test_19_reject_forged_baseline(self):self.rejects(lambda d:d['baseline_polygon'][0].__setitem__(0,'0'))
    def test_20_reject_false_area(self):self.rejects(lambda d:d.__setitem__('new_area_exact','1'))
    def test_21_reject_false_improvement(self):self.rejects(lambda d:d.__setitem__('area_reduction_exact','100'))
    def test_22_reject_changed_facet_normal(self):
        self.rejects(lambda d:d['facet_normals_exact'][1].__setitem__(0,'0'))
    def test_23_reject_changed_support(self):
        self.rejects(lambda d:d['new_facet_support_rhs_exact'].__setitem__(3,'0'))
    def test_24_reject_missing_path(self):self.rejects(lambda d:d['placements'].pop())
    def test_25_reject_reordered_path(self):
        self.rejects(lambda d:d['placements'][15].__setitem__('path_index',14))
    def test_26_reject_wrong_angle_subcell(self):
        self.rejects(lambda d:d['placements'][0].__setitem__('angle_subcell_index',31))
    def test_27_reject_noncanonical_translation(self):
        self.rejects(lambda d:d['placements'][0]['translation'].__setitem__(0,'0/2'))
    def test_28_reject_forged_translation(self):
        self.rejects(lambda d:d['placements'][100]['translation'].__setitem__(1,'9'))
    def test_29_reject_forged_margin(self):
        self.rejects(lambda d:d['placements'][555].__setitem__('min_certified_slack_exact','9'))
    def test_30_reject_forged_counts(self):
        self.rejects(lambda d:d['subcell_usage_counts'].__setitem__(0,999))
    def test_31_reject_forged_global_min(self):
        self.rejects(lambda d:d.__setitem__('global_min_slack_exact','1'))
    def test_32_reject_next_gap_path(self):
        self.rejects(lambda d:d['next_erosion_probe'].__setitem__('first_catalog_gap_path_index',6))
    def test_33_reject_premature_global_optimum(self):
        self.rejects(lambda d:d.__setitem__('global_moser_optimum_proved',True))
    def test_34_reject_lean_claim(self):self.rejects(lambda d:d.__setitem__('lean_machine_checked',True))
    def test_35_reject_angle_exhaustion_claim(self):
        self.rejects(lambda d:d.__setitem__('all_rotation_angles_exhausted',True))
    def test_36_reject_wrong_outcome(self):self.rejects(lambda d:d.__setitem__('outcome','UNIVERSAL_MOSER_PROVED'))
    def test_37_reject_false_budged_full(self):
        d=copy.deepcopy(self.budget)
        d['dictionary_exhausted']=True
        self.assertFalse(verify(d).accepted)
    def test_38_reject_false_budget_probe(self):
        d=copy.deepcopy(self.budget)
        d['next_erosion_probe']=self.main['next_erosion_probe']
        self.assertFalse(verify(d).accepted)
    def test_39_reject_bool_for_path(self):self.rejects(lambda d:d['placements'][0].__setitem__('path_index',True))
    def test_40_serialization_deterministic(self):
        s=json.dumps(self.main,sort_keys=True,ensure_ascii=False)
        self.assertEqual(c.digest(json.loads(s)),c.digest(self.main))
