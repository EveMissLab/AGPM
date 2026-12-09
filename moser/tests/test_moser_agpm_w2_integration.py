"""W2 AGPM-M1 + W1 nested proof and adversarial mutation tests.

No skip: dependency failure is a failed test on the requested Windows worktree.
"""
from __future__ import annotations
import copy
import json
from pathlib import Path
import unittest
from eml_t2a.agpm.moser_w0_core import digest
from eml_t2a.agpm.moser_w2_prover import issue
from eml_t2a.agpm.moser_w2_checker import verify
SAMPLE=Path(__file__).resolve().parents[1]/'examples/agpm_moser_w2_robust_tubes.json'

class TestW2Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=json.loads(SAMPLE.read_text(encoding='utf-8'))
        cls.cert=issue(cls.source)
        result=verify(cls.cert)
        if not result.accepted:raise AssertionError('W2 source failed baseline: '+result.detail)

    def reject(self,op):
        obj=copy.deepcopy(self.cert)
        op(obj)
        self.assertFalse(verify(obj).accepted)

    def test_pass(self):
        v=verify(self.cert)
        self.assertTrue(v.accepted)
        self.assertEqual(v.verdict,'ACCEPTED_ROBUST_FAMILY_TUBES')
    def test_scope(self):
        self.assertFalse(self.cert['global_moser_proved'])
        self.assertFalse(self.cert['complete_finite_net_certified'])
        self.assertFalse(self.cert['all_unit_length_curves_covered'])
        self.assertEqual((self.cert['family_count'],self.cert['cell_count'],self.cert['m1_margin_witness_count']),(3,4,28))
    def test_deterministic(self):self.assertEqual(issue(self.source),self.cert)
    def test_area(self):self.assertEqual(self.cert['container_area_exact'],'1089/1024')
    def test_mesh(self):self.assertEqual(self.cert['mesh_lemma']['euclidean_uniform_error_upper'],'1/128')
    def test_orientation_gate(self):
        self.assertEqual(self.cert['orientation_reversing_cell_count'],1)
        self.assertEqual(self.cert['positive_radius_cell_count'],4)
        self.assertFalse(self.cert['all_placements_in_SE2'])
    def test_no_overstated_global_proof(self):self.reject(lambda c:c.__setitem__('global_moser_proved',True))
    def test_no_universal_curves(self):self.reject(lambda c:c.__setitem__('all_unit_length_curves_covered',True))
    def test_no_finite_net_claim(self):self.reject(lambda c:c.__setitem__('complete_finite_net_certified',True))
    def test_no_lean_claim(self):self.reject(lambda c:c.__setitem__('lean_machine_checked',True))
    def test_no_bound_claim(self):self.reject(lambda c:c.__setitem__('external_bound_improved',True))
    def test_reject_false_se2_scope(self):self.reject(lambda c:c.__setitem__('all_placements_in_SE2',True))
    def test_reject_orientation_count(self):self.reject(lambda c:c.__setitem__('orientation_reversing_cell_count',0))
    def test_reject_positive_radii_count(self):self.reject(lambda c:c.__setitem__('positive_radius_cell_count',3))
    def test_reject_forged_area(self):self.reject(lambda c:c.__setitem__('container_area_exact','1'))
    def test_reject_hash(self):self.reject(lambda c:c.__setitem__('source_sha256','0'*64))
    def test_reject_invalid_w1_inner(self):self.reject(lambda c:c['w1_certificate'].__setitem__('global_moser_proved',True))
    def test_reject_missing_w1(self):self.reject(lambda c:c.pop('w1_certificate'))
    def test_reject_missing_second_endpoint(self):self.reject(lambda c:c['families'][0]['cells'][0]['endpoints'].pop())
    def test_reject_changed_motion_vertex(self):self.reject(lambda c:c['families'][2]['cells'][0]['endpoints'][0]['vertices'][0].__setitem__(0,'1'))
    def test_reject_forged_clearance(self):self.reject(lambda c:c['families'][2]['cells'][0]['endpoints'][0].__setitem__('minimum_linf_clearance','1'))
    def test_reject_m1_witness(self):self.reject(lambda c:c['families'][0]['cells'][0]['endpoints'][0]['m1_margin_witnesses'][0].__setitem__('witness',['0','0']))
    def test_reject_margin_formula(self):self.reject(lambda c:c['families'][0]['cells'][0]['endpoints'][0]['m1_margin_witnesses'][0].__setitem__('formula',{'tag':'band','axis':0,'lower':'0','upper':'1'}))
    def test_reject_radius_overstated_even_after_hash(self):
        def op(c):
            c['source']['family_tubes'][2]['cell_radii'][0]='1/8'
            c['source_sha256']=digest(c['source'])
            c['families'][2]['cells'][0]['radius']='1/8'
        self.reject(op)
    def test_reject_fake_mesh_bound(self):self.reject(lambda c:c['mesh_lemma'].__setitem__('euclidean_uniform_error_upper','0'))
    def test_reject_fake_grid_count(self):self.reject(lambda c:c['mesh_lemma'].__setitem__('quantization_grid_points_per_axis',2))
    def test_reject_mesh_exhaustion(self):self.reject(lambda c:c['mesh_lemma'].__setitem__('dictionary_exhaustion_certified',True))
    def test_reject_forged_net_input_even_after_hash(self):
        def op(c):
            c['source']['approximation_plan']['dictionary_complete']=True
            c['source_sha256']=digest(c['source'])
        self.reject(op)
    def test_reject_wrong_nested_w1_source_even_after_hash(self):
        def op(c):
            c['source']['w1_source']['families'][0]['base_point_affine'][0][0]='1/16'
            c['source_sha256']=digest(c['source'])
        self.reject(op)
    def test_reject_wrong_container_even_after_hash(self):
        def op(c):
            c['source']['container_polygon'][0]=['0','0']
            c['source_sha256']=digest(c['source'])
        self.reject(op)
    def test_reject_claim(self):self.reject(lambda c:c.__setitem__('claim','ALL_CURVES'))
    def test_reject_boolean_int(self):self.reject(lambda c:c.__setitem__('m1_margin_witness_count',True))
    def test_reject_reordered_families(self):self.reject(lambda c:c['families'].reverse())
    def test_reject_outer_polygon_tightening(self):
        altered=copy.deepcopy(self.source)
        altered['container_polygon']=altered['w1_source']['polygon']
        with self.assertRaises(ValueError):issue(altered)
    def test_se2_subset_has_valid_strong_scope(self):
        modified=copy.deepcopy(self.source)
        modified['w1_source']['families']=modified['w1_source']['families'][:2]
        modified['family_tubes']=modified['family_tubes'][:2]
        result=issue(modified)
        self.assertTrue(verify(result).accepted)
        self.assertTrue(result['all_placements_in_SE2'])
        self.assertEqual(result['orientation_reversing_cell_count'],0)
    def test_zero_radius_original_polygon_is_allowed(self):
        modified=copy.deepcopy(self.source)
        modified['container_polygon']=copy.deepcopy(modified['w1_source']['polygon'])
        for t in modified['family_tubes']:t['cell_radii']=['0']*len(t['cell_radii'])
        result=issue(modified)
        self.assertTrue(verify(result).accepted)
        self.assertEqual(result['positive_radius_cell_count'],0)

if __name__=='__main__':unittest.main()
