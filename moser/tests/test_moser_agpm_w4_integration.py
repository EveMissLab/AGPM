"""W4 real AGPM-M1 integration, independently rebuilt first-fit placements."""
import unittest
from copy import deepcopy
from pathlib import Path
import json
from eml_t2a.agpm.moser_w4_prover import issue
from eml_t2a.agpm.moser_w4_checker import verify
from eml_t2a.agpm.moser_w3_checker import sha

ROOT=Path(__file__).resolve().parents[1]

class W4Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        x=json.loads((ROOT/'examples/agpm_moser_w4_motion_catalogs.json').read_text(encoding='utf-8'))
        cls.receipts=[issue(case) for case in x['cases']]
        cls.full=cls.receipts[0]
    def assert_rejected(self,edit,profile=0):
        cert=deepcopy(self.receipts[profile]);edit(cert)
        result=verify(cert)
        self.assertFalse(result.accepted,str(result))
    def test_00_all_4_independent_validations(self):
        for c in self.receipts:
            self.assertTrue(verify(c).accepted)
    def test_01_exact_full_se2(self):
        c=self.full
        self.assertEqual((c['dictionary']['total_paths'],len(c['placements']),c['agpm_m1_witness_count']),
                         (1089,1089,79))
        self.assertEqual(c['container_area_exact'],'63/16')
        self.assertTrue(c['se2_cover_certified_by_this_receipt'])
    def test_02_budget_not_exhausted(self):
        c=self.receipts[1]
        self.assertEqual(c['outcome'],'NOT_EXHAUSTED')
        self.assertEqual(c['dictionary']['processed_paths'],40)
        self.assertFalse(c['covers_all_normalized_1_lipschitz_curves'])
    def test_03_catalog_failure_not_counterexample(self):
        c=self.receipts[2]
        self.assertEqual(c['outcome'],'FINITE_CATALOG_INSUFFICIENT')
        self.assertTrue(c['unplaced_path_indices'])
        self.assertFalse(c['finite_catalog_failure_is_counterexample'])
    def test_04_reflection_e2_only(self):
        c=self.receipts[3]
        self.assertTrue(c['reflection_used'])
        self.assertFalse(c['all_accepted_placements_in_SE2'])
        self.assertTrue(c['e2_cover_certified_by_this_receipt'])
        self.assertFalse(c['se2_cover_certified_by_this_receipt'])
    def test_05_source_sha(self):self.assert_rejected(lambda c:c.update(source_sha256='0'*64))
    def test_06_source_tamper(self):self.assert_rejected(lambda c:c['source'].update(grid_step='1/8'))
    def test_07_unlicensed_policy_even_resigned(self):
        def bad(c):
            c['source']['orientation_policy']='NONSTANDARD'
            c['source_sha256']=sha(c['source'])
        self.assert_rejected(bad)
    def test_08_reflection_in_se2_even_resigned(self):
        def bad(c):
            c['source']['rotations'][0]['handedness']=-1
            c['source_sha256']=sha(c['source'])
        self.assert_rejected(bad)
    def test_09_bad_isometry_even_resigned(self):
        def bad(c):
            c['source']['rotations'][0]['cos']='1/2'
            c['source_sha256']=sha(c['source'])
        self.assert_rejected(bad)
    def test_10_total_paths_tamper(self):self.assert_rejected(lambda c:c['dictionary'].update(total_paths=1088))
    def test_11_processed_paths_tamper(self):self.assert_rejected(lambda c:c['dictionary'].update(processed_paths=1088))
    def test_12_wrong_net_hash(self):self.assert_rejected(lambda c:c['dictionary'].update(all_paths_sha256='0'*64))
    def test_13_wrong_prefix_hash(self):self.assert_rejected(lambda c:c['dictionary'].update(prefix_sha256='0'*64))
    def test_14_epsilon_understatement(self):self.assert_rejected(lambda c:c['dictionary'].update(epsilon='1/4'))
    def test_15_exhaustion_flip(self):self.assert_rejected(lambda c:c['dictionary'].update(exhausted=False))
    def test_16_wrong_area(self):self.assert_rejected(lambda c:c.update(container_area_exact='3'))
    def test_17_placement_dropped(self):self.assert_rejected(lambda c:c['placements'].pop())
    def test_18_placement_reordered(self):self.assert_rejected(lambda c:c['placements'].reverse())
    def test_19_path_index_wrong(self):self.assert_rejected(lambda c:c['placements'][0].update(path_index=7))
    def test_20_path_index_bool(self):self.assert_rejected(lambda c:c['placements'][1].update(path_index=True))
    def test_21_wrong_rotation(self):self.assert_rejected(lambda c:c['placements'][0].update(rotation_index=1))
    def test_22_rotation_bool(self):self.assert_rejected(lambda c:c['placements'][0].update(rotation_index=True))
    def test_23_translation_forgery(self):self.assert_rejected(lambda c:c['placements'][0]['translation'].__setitem__(0,'999'))
    def test_24_drop_vertex_index(self):self.assert_rejected(lambda c:c['placements'][0]['vertex_indices'].pop())
    def test_25_bool_vertex_index(self):self.assert_rejected(lambda c:c['placements'][0]['vertex_indices'].__setitem__(0,True))
    def test_26_fake_unplaced(self):self.assert_rejected(lambda c:c['unplaced_path_indices'].append(1088))
    def test_27_delete_missing_failure(self):self.assert_rejected(lambda c:c['unplaced_path_indices'].clear(),2)
    def test_28_change_m1_vertex_count(self):self.assert_rejected(lambda c:c.update(agpm_m1_witness_count=80))
    def test_29_drop_m1_vertex(self):self.assert_rejected(lambda c:c['vertex_witnesses'].pop())
    def test_30_change_m1_point(self):self.assert_rejected(lambda c:c['vertex_witnesses'][0].update(point=['0','0']))
    def test_31_change_m1_formula(self):
        self.assert_rejected(lambda c:c['vertex_witnesses'][0]['m1_witness'].update(formula={'tag':'band'}))
    def test_32_change_m1_witness(self):self.assert_rejected(lambda c:c['vertex_witnesses'][0]['m1_witness'].update(witness=['2','2']))
    def test_33_change_m1_claim(self):self.assert_rejected(lambda c:c['vertex_witnesses'][0]['m1_witness'].update(claim='FULL_PROVED'))
    def test_34_change_m1_box(self):self.assert_rejected(lambda c:c['vertex_witnesses'][0]['m1_witness'].update(box=[['0','1'],['0','1']]))
    def test_35_reflection_flip(self):self.assert_rejected(lambda c:c.update(reflection_used=True))
    def test_36_se2_flag_flip(self):self.assert_rejected(lambda c:c.update(all_accepted_placements_in_SE2=False))
    def test_37_cover_flag_flip(self):self.assert_rejected(lambda c:c.update(covers_all_normalized_1_lipschitz_curves=False))
    def test_38_partial_illegal_promotion(self):self.assert_rejected(lambda c:c.update(covers_all_normalized_1_lipschitz_curves=True),1)
    def test_39_finite_catalog_illegal_promotion(self):self.assert_rejected(lambda c:c.update(e2_cover_certified_by_this_receipt=True),2)
    def test_40_e2_se2_mislabel(self):self.assert_rejected(lambda c:c.update(se2_cover_certified_by_this_receipt=True),3)
    def test_41_optimality_forgery(self):self.assert_rejected(lambda c:c.update(optimal_moser_cover_proved=True))
    def test_42_competitive_bound_forgery(self):self.assert_rejected(lambda c:c.update(competitive_moser_bound_proved=True))
    def test_43_counterexample_forgery(self):self.assert_rejected(lambda c:c.update(finite_catalog_failure_is_counterexample=True),2)
    def test_44_lean_forgery(self):self.assert_rejected(lambda c:c.update(lean_machine_checked=True))
    def test_45_note_forgery(self):self.assert_rejected(lambda c:c.update(note='Moser conjecture solved'))
    def test_46_extra_field(self):self.assert_rejected(lambda c:c.update(extra=True))
    def test_47_duplicate_placement(self):self.assert_rejected(lambda c:c['placements'].append(c['placements'][0]))
    def test_48_schema_forgery(self):self.assert_rejected(lambda c:c.update(schema='agpm-moser-w4-fake'))
    def test_49_bridge_forgery(self):self.assert_rejected(lambda c:c.update(bridge='CLAIM_ALL_CURVES_WITHOUT_NET'))
    def test_50_bad_midpoint_policy(self):
        # A catalog entry with a forged translation (rather than canonical bbox center) is rejected.
        self.assert_rejected(lambda c:c['placements'][100].update(translation=['0','0']))
    def test_51_witness_index_reordered(self):
        self.assert_rejected(lambda c:c['vertex_witnesses'].reverse())
    def test_52_stated_overapproximation_needed(self):
        self.assert_rejected(lambda c:c['dictionary'].update(rounded_paths_are_length_one_not_guaranteed=False))

if __name__=='__main__':unittest.main()
