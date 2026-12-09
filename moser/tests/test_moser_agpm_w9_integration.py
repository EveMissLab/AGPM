"""W9 end-to-end and adversarial replay; forged records must be rejected."""
import unittest,json,copy
from pathlib import Path
from eml_t2a.agpm.moser_w9_prover import issue
from eml_t2a.agpm.moser_w9_checker import verify
from eml_t2a.agpm.moser_w0_core import digest
ROOT=Path(__file__).resolve().parents[1]

class W9IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p8=json.loads((ROOT/'evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json').read_text())['profiles'][0]['certificate']
        cls.src=json.loads((ROOT/'examples/agpm_moser_w9_joint_cases.json').read_text())['cases']
        cls.cert=issue(cls.src[0],cls.p8)
        cls.budget_cert=issue(cls.src[1],cls.p8)
    def falsify(self,mutation):
        c=copy.deepcopy(self.cert);mutation(c)
        result=verify(c)
        self.assertFalse(result.accepted,result)
        self.assertEqual(result.verdict,'REJECTED')
    def test_01_full_certificate(self):self.assertTrue(verify(self.cert).accepted)
    def test_02_budget_certificate(self):self.assertTrue(verify(self.budget_cert).accepted)
    def test_03_expected_statuses(self):
        self.assertEqual(self.cert['outcome'],'CERTIFIED_JOINT_FINITE_CATALOG_AREA_WINNER')
        self.assertEqual(self.budget_cert['outcome'],'CERTIFIED_JOINT_BUDGETED_CATALOG_IMPROVEMENT')
    def test_04_against_optimum(self):
        self.assertFalse(self.cert['global_moser_optimum_proved'])
        self.assertFalse(self.cert['competitive_new_moser_bound_proved'])
    def test_05_parent_changed(self):self.falsify(lambda c:c['parent_w8_main_certificate'].__setitem__('new_area_exact','1'))
    def test_06_parent_digest_changed(self):self.falsify(lambda c:c.__setitem__('parent_w8_main_certificate_sha256','0'*64))
    def test_07_catalog_smaller(self):self.falsify(lambda c:c.__setitem__('selected_catalog_index',1))
    def test_08_area_forged(self):self.falsify(lambda c:c.__setitem__('new_area_exact','1/8'))
    def test_09_rationale_forged(self):self.falsify(lambda c:c.__setitem__('note','proved universal Moser optimum'))
    def test_10_reflection_forged(self):self.falsify(lambda c:c.__setitem__('se2_cover_certified_subject_to_w3_bridge',False))
    def test_11_source_policy_changed(self):self.falsify(lambda c:c['source'].__setitem__('max_catalog_candidates',4))
    def test_12_facet_normal_changed(self):self.falsify(lambda c:c['new_normals_exact'][3].__setitem__(0,'2'))
    def test_13_translation_changed(self):self.falsify(lambda c:c['placements'][30].__setitem__('translation',['999','999']))
    def test_14_missing_path(self):self.falsify(lambda c:c['placements'].pop())
    def test_15_witness_changed(self):self.falsify(lambda c:c['m1_midpoint_witnesses'][1].__setitem__('point',['0','0']))
    def test_16_m1_formula_changed(self):self.falsify(lambda c:c['m1_midpoint_witnesses'][1]['m1_witness'].__setitem__('claim','FULL_PROVED'))
    def test_17_invalid_end(self):self.falsify(lambda c:c.__setitem__('catalog_exhausted',False))
    def test_18_invalid_continuous(self):self.falsify(lambda c:c.__setitem__('all_rotation_angles_exhausted',True))
    def test_19_wrong_offset(self):self.falsify(lambda c:c['source'].__setitem__('support_inward_steps',36))
    def test_20_round_trip(self):
        y=issue(self.src[0],self.p8)
        self.assertEqual(digest(y),digest(self.cert))

if __name__=='__main__':unittest.main()
