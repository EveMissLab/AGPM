"""W5 strict independent verification, receipt tamper gates and scope controls."""
import json
from pathlib import Path
import unittest
from copy import deepcopy
from fractions import Fraction as F
from eml_t2a.agpm.moser_w5_prover import issue
from eml_t2a.agpm.moser_w5_checker import verify,halfplane_maximum,read_source,enclosures
from eml_t2a.agpm.moser_w5_core import certified_interval_placement
from eml_t2a.agpm.moser_w3_checker import dictionary

ROOT=Path(__file__).resolve().parents[1]

class W5Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=json.loads((ROOT/'examples/agpm_moser_w5_angle_cells.json').read_text(encoding='utf-8'))['cases']
        cls.recs=[issue(c) for c in cls.cases]
        for r in cls.recs:
            assert verify(r).accepted
    def reject(self,fn,which=0):
        r=deepcopy(self.recs[which]);fn(r)
        res=verify(r)
        self.assertFalse(res.accepted,(res,r['source']['id']))
    def test_all_four_profiles_accepted(self):
        for rec in self.recs:self.assertTrue(verify(rec).accepted)
    def test_complete_se2(self):
        r=self.recs[0]
        self.assertEqual(r['outcome'],'EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED')
        self.assertTrue(r['se2_cover_certified_subject_to_bridge'])
        self.assertTrue(r['covers_normalized_curve_class_subject_to_bridge'])
    def test_complete_1089(self):self.assertEqual(len(self.recs[0]['placements']),1089)
    def test_eight_edges(self):self.assertEqual(len(self.recs[0]['source']['container_polygon']),8)
    def test_exact_area(self):self.assertEqual(self.recs[0]['container_area_exact'],'2145/512')
    def test_79_midpoint_witnesses(self):self.assertEqual(self.recs[0]['agpm_m1_midpoint_witness_count'],79)
    def test_all_bounds_closed(self):
        for r in self.recs:
            for v in r['placements']:
                self.assertLessEqual(F(v['worst_case_halfplane_upper']),0)
    def test_nonzero_angles(self):
        for r in self.recs:
            for v in r['trig_enclosures']:
                self.assertLess(F(v['t_lower']),F(v['t_upper']))
    def test_partial_budget_status(self):
        r=self.recs[1]
        self.assertEqual(r['outcome'],'NOT_EXHAUSTED')
        self.assertFalse(r['covers_normalized_curve_class_subject_to_bridge'])
    def test_partial_path_count(self):self.assertEqual(len(self.recs[1]['placements']),40)
    def test_insufficient_catalog_status(self):
        r=self.recs[2]
        self.assertEqual(r['outcome'],'FINITE_ANGLE_CATALOG_INSUFFICIENT')
        self.assertTrue(r['unplaced_path_indices'])
        self.assertFalse(r['covers_normalized_curve_class_subject_to_bridge'])
        self.assertFalse(r['finite_catalog_failure_is_counterexample'])
    def test_reflection_is_explicit(self):
        r=self.recs[3]
        self.assertTrue(r['reflection_used'])
        self.assertFalse(r['se2_cover_certified_subject_to_bridge'])
        self.assertTrue(r['e2_cover_certified_subject_to_bridge'])
    def test_m1_only_midpoint(self):
        r=self.recs[0]
        self.assertIn('midpoints only',r['note'])
        self.assertEqual(r['m1_midpoint_witnesses'][0]['m1_witness']['claim'],'WITNESS_PROVED')
    def test_two_independent_interval_engines_agree(self):
        source=self.cases[0]
        poly,area,n,q,budget,policy,cells=read_source(source)
        paths=dictionary(n,q)
        for p in paths[::79]:
            for cell in cells:
                x=certified_interval_placement(p,cell,poly,F(1,2))
                trans,points,upper=halfplane_maximum(p,cell,poly,F(1,2))
                self.assertEqual(x is not None,upper<=0)
                if x is not None:self.assertEqual((x[0],x[1],x[2],x[3]),(trans[0],trans[1],points,upper))
    def test_no_global_optimality_claim(self):
        for rec in self.recs:
            self.assertFalse(rec['optimal_moser_proved'])
            self.assertFalse(rec['competitive_new_moser_bound_proved'])
            self.assertFalse(rec['lean_machine_checked'])
    def test_source_mismatch(self):self.reject(lambda r:r['source'].update({'path_budget':100}))
    def test_source_hash_forged(self):self.reject(lambda r:r.update({'source_sha256':'0'*64}))
    def test_invalid_schema(self):self.reject(lambda r:r.update({'schema':'fake'}))
    def test_invalid_scope(self):self.reject(lambda r:r.update({'scope':'GENERAL_THEOREM'}))
    def test_invalid_bridge(self):self.reject(lambda r:r.update({'bridge':'MAGIC'}))
    def test_extra_receipt_key(self):self.reject(lambda r:r.update({'replay_claim':'proved'}))
    def test_missing_receipt_key(self):self.reject(lambda r:r.pop('dictionary'))
    def test_area_forged(self):self.reject(lambda r:r.update({'container_area_exact':'1/4'}))
    def test_count_forged(self):self.reject(lambda r:r['dictionary'].update({'total_paths':1088}))
    def test_processed_count_forged(self):self.reject(lambda r:r['dictionary'].update({'processed_paths':1088}))
    def test_path_hash_forged(self):self.reject(lambda r:r['dictionary'].update({'all_paths_sha256':'f'*64}))
    def test_prefix_hash_forged(self):self.reject(lambda r:r['dictionary'].update({'prefix_sha256':'0'*64}))
    def test_epsilon_forged(self):self.reject(lambda r:r['dictionary'].update({'epsilon':'0'}))
    def test_exhausted_false(self):self.reject(lambda r:r['dictionary'].update({'exhausted':False}))
    def test_unit_length_flag_forged(self):self.reject(lambda r:r['dictionary'].update({'rounded_paths_not_assumed_unit_length':False}))
    def test_trig_cos_lower_forged(self):self.reject(lambda r:r['trig_enclosures'][0].update({'cos_lower':'0'}))
    def test_trig_sin_upper_forged(self):self.reject(lambda r:r['trig_enclosures'][0].update({'sin_upper':'1'}))
    def test_trig_half_angle_upper_forged(self):self.reject(lambda r:r['trig_enclosures'][0].update({'t_upper':'5'}))
    def test_trig_hand_forged(self):self.reject(lambda r:r['trig_enclosures'][0].update({'handedness':-1}))
    def test_trig_missing_cell(self):self.reject(lambda r:r['trig_enclosures'].pop())
    def test_angle_radius_source_tamper(self):
        self.reject(lambda r:r['source']['angle_cells'][0].update({'half_angle_radius':'1/2'}))
    def test_placement_missing(self):self.reject(lambda r:r['placements'].pop())
    def test_placement_duplicate(self):self.reject(lambda r:r['placements'].append(deepcopy(r['placements'][0])))
    def test_placement_reordered(self):self.reject(lambda r:r['placements'].reverse())
    def test_placement_index_forged(self):self.reject(lambda r:r['placements'][0].update({'path_index':500}))
    def test_placement_cell_index_forged(self):self.reject(lambda r:r['placements'][0].update({'angle_cell_index':3}))
    def test_translation_forged(self):self.reject(lambda r:r['placements'][0]['translation'].__setitem__(0,'1'))
    def test_midpoint_index_forged(self):self.reject(lambda r:r['placements'][0]['midpoint_vertex_indices'].__setitem__(0,999))
    def test_residual_forged(self):self.reject(lambda r:r['placements'][0].update({'worst_case_halfplane_upper':'0'}))
    def test_unplaced_incomplete(self):self.reject(lambda r:r['unplaced_path_indices'].pop(),which=2)
    def test_unplaced_fake(self):self.reject(lambda r:r['unplaced_path_indices'].append(7))
    def test_missing_m1_witness(self):self.reject(lambda r:r['m1_midpoint_witnesses'].pop())
    def test_m1_point_forged(self):self.reject(lambda r:r['m1_midpoint_witnesses'][0].update({'point':['0','999']}))
    def test_m1_claim_forged(self):self.reject(lambda r:r['m1_midpoint_witnesses'][0]['m1_witness'].update({'claim':'FULL_PROVED'}))
    def test_m1_formula_forged(self):self.reject(lambda r:r['m1_midpoint_witnesses'][0]['m1_witness'].update({'formula':{'tag':'not','child':{'tag':'band','axis':0,'lower':'0','upper':'1'}}}))
    def test_m1_box_forged(self):self.reject(lambda r:r['m1_midpoint_witnesses'][0]['m1_witness'].update({'box':[['0','1'],['0','1']]}))
    def test_m1_count_forged(self):self.reject(lambda r:r.update({'agpm_m1_midpoint_witness_count':1}))
    def test_interval_verified_label_forged(self):self.reject(lambda r:r.update({'all_selected_rotation_intervals_verified':False}))
    def test_status_forged(self):self.reject(lambda r:r.update({'outcome':'EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED'}),which=1)
    def test_all_curves_claim_on_partial_rejected(self):self.reject(lambda r:r.update({'covers_normalized_curve_class_subject_to_bridge':True}),which=1)
    def test_all_curves_claim_on_catalog_gap_rejected(self):self.reject(lambda r:r.update({'covers_normalized_curve_class_subject_to_bridge':True}),which=2)
    def test_false_se2_reflection_rejected(self):self.reject(lambda r:r.update({'se2_cover_certified_subject_to_bridge':True}),which=3)
    def test_reflection_flag_forged(self):self.reject(lambda r:r.update({'reflection_used':False}),which=3)
    def test_false_e2_claim_rejected(self):self.reject(lambda r:r.update({'e2_cover_certified_subject_to_bridge':False}),which=0)
    def test_optimum_false_promotion(self):self.reject(lambda r:r.update({'optimal_moser_proved':True}))
    def test_competitive_false_promotion(self):self.reject(lambda r:r.update({'competitive_new_moser_bound_proved':True}))
    def test_catalog_failure_as_counterexample(self):self.reject(lambda r:r.update({'finite_catalog_failure_is_counterexample':True}),which=2)
    def test_lean_false_promotion(self):self.reject(lambda r:r.update({'lean_machine_checked':True}))
    def test_note_changed(self):self.reject(lambda r:r.update({'note':'Moser is solved'}))
    def test_point_witness_modified(self):self.reject(lambda r:r['m1_midpoint_witnesses'][0]['m1_witness']['witness'].__setitem__(0,'123'))

if __name__=='__main__':unittest.main()
