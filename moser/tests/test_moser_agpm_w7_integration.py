"""W7 exact full-corpus/M1 integrations and mutation-failure drills."""
from __future__ import annotations
from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w7_checker as checker,moser_w7_prover as producer
from eml_t2a.agpm import moser_w0_core as core

class W7IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous=json.loads((ROOT/'evidence/AGPM_MOSER_W6_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
        cls.parent=previous['profiles'][0]['certificate']['best_w5_certificate']
        data=json.loads((ROOT/'examples/agpm_moser_w7_facet_descent_cases.json').read_text(encoding='utf-8'))
        cls.sources=data['cases']
        cls.a=producer.issue(cls.sources[0],cls.parent)
        cls.b=producer.issue(cls.sources[1],cls.parent)

    def assertRejected(self,mutate):
        r=copy.deepcopy(self.a);mutate(r)
        v=checker.verify(r)
        self.assertFalse(v.accepted,v)
        self.assertEqual(v.verdict,'REJECTED')

    def test_01_full_proof_pass(self):self.assertTrue(checker.verify(self.a).accepted)
    def test_02_budgeted_proof_pass(self):self.assertTrue(checker.verify(self.b).accepted)
    def test_03_correct_full_status(self):self.assertEqual(self.a['outcome'],'CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP')
    def test_04_correct_budget_status(self):self.assertEqual(self.b['outcome'],'CERTIFIED_EIGHT_FACET_BUDGETED_DESCENT')
    def test_05_parent_w5_1089(self):self.assertEqual(self.a['parent_w5_certificate']['dictionary']['total_paths'],1089)
    def test_06_optimized_w5_1089(self):self.assertEqual(len(self.a['optimized_w5_certificate']['placements']),1089)
    def test_07_optimized_w5_m1(self):self.assertEqual(self.a['optimized_w5_certificate']['agpm_m1_midpoint_witness_count'],79)
    def test_08_group_se2(self):self.assertTrue(self.a['optimized_w5_certificate']['se2_cover_certified_subject_to_bridge'])
    def test_09_source_hash(self):self.assertEqual(self.a['source_sha256'],core.digest(self.sources[0]))
    def test_10_parent_digest_pinned(self):self.assertEqual(self.a['parent_w5_certificate_sha256'],checker.PARENT_CERT_SHA)
    def test_11_deterministic_source(self):self.assertEqual(producer.issue(self.sources[0],self.parent),self.a)
    def test_12_version_tamper_rejected(self):self.assertRejected(lambda r:r.__setitem__('schema','wrong'))
    def test_13_extra_key_rejected(self):self.assertRejected(lambda r:r.__setitem__('unknown',False))
    def test_14_pinned_source_rejected(self):self.assertRejected(lambda r:r['source'].__setitem__('parent_source_sha256','0'*64))
    def test_15_source_digest_rejected(self):self.assertRejected(lambda r:r.__setitem__('source_sha256','0'*64))
    def test_16_parent_cert_tamper_rejected(self):self.assertRejected(lambda r:r['parent_w5_certificate']['placements'][0].__setitem__('path_index',999))
    def test_17_parent_fingerprint_rejected(self):self.assertRejected(lambda r:r.__setitem__('parent_w5_certificate_sha256','0'*64))
    def test_18_fake_normal_rejected(self):self.assertRejected(lambda r:r['eight_facet_normals'][2].__setitem__(0,'2'))
    def test_19_slack_inflation_rejected(self):self.assertRejected(lambda r:r['certified_base_facet_slack_exact'].__setitem__(2,'10'))
    def test_20_trace_disappearance_rejected(self):self.assertRejected(lambda r:r['search_trace'].pop())
    def test_21_trace_area_forge_rejected(self):self.assertRejected(lambda r:r['search_trace'][3].__setitem__('area_exact','0'))
    def test_22_move_order_swap_rejected(self):self.assertRejected(lambda r:r['search_trace'][0].__setitem__('facet_index',7))
    def test_23_offset_tamper_rejected(self):self.assertRejected(lambda r:r['chosen_offset_steps'].__setitem__(1,95))
    def test_24_center_shift_tamper_rejected(self):self.assertRejected(lambda r:r['center_shift_exact'].__setitem__(0,'0'))
    def test_25_polygon_vertex_tamper_rejected(self):self.assertRejected(lambda r:r['new_container_polygon'][0].__setitem__(0,'0'))
    def test_26_area_decrease_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('area_reduction_exact','1'))
    def test_27_new_area_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('new_area_exact','1/10'))
    def test_28_parent_area_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('base_area_exact','0'))
    def test_29_optimized_w5_changed_rejected(self):self.assertRejected(lambda r:r['optimized_w5_certificate']['placements'][0].__setitem__('angle_cell_index',0))
    def test_30_optimized_w5_claim_rejected(self):self.assertRejected(lambda r:r['optimized_w5_certificate'].__setitem__('optimal_moser_proved',True))
    def test_31_unrestricted_angles_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('unrestricted_rotation_optimization_proved',True))
    def test_32_new_world_record_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('new_competitive_moser_bound_proved',True))
    def test_33_global_claim_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('global_moser_optimum_proved',True))
    def test_34_lean_claim_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('lean_machine_checked',True))
    def test_35_parent_transport_forge_rejected(self):self.assertRejected(lambda r:r.__setitem__('all_original_interval_placements_transportable',False))
    def test_36_truncated_budget_claim_rejected(self):self.assertRejected(lambda r:r.__setitem__('search_terminal_reason','BUDGET_EXHAUSTED'))
    def test_37_unsupported_float_rejected(self):self.assertRejected(lambda r:r['source'].__setitem__('offset_denominator',8192.0))
    def test_38_wrong_doc_guard_rejected(self):self.assertRejected(lambda r:r.__setitem__('note','Solved!'))
    def test_39_angle_interval_tamper_rejected(self):self.assertRejected(lambda r:r['optimized_w5_certificate']['trig_enclosures'][0].__setitem__('sin_upper','100'))
    def test_40_m1_witness_tamper_rejected(self):self.assertRejected(lambda r:r['optimized_w5_certificate']['m1_midpoint_witnesses'][0]['m1_witness'].__setitem__('claim','FULL_PROVED'))

if __name__=='__main__':unittest.main()
