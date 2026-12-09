"""W15 full parent-linked verification, shape tampering and false universal claims."""
from __future__ import annotations
from pathlib import Path
import unittest,copy,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w15_checker import verify
from eml_t2a.agpm.moser_w14_checker import sha
from eml_t2a.agpm.moser_w15_prover import source_check,issue

class W15Integrated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=json.loads((ROOT/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.parent=raw['profiles'][0]['certificate']
        cls.receipt=json.loads((ROOT/'evidence/AGPM_MOSER_W15_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.full=cls.receipt['profiles'][0]['certificate']
        cls.budget=cls.receipt['profiles'][1]['certificate']

    def false(self,mutation,parent=None):
        cert=copy.deepcopy(self.full)
        mutation(cert)
        self.assertFalse(verify(cert,self.parent if parent is None else parent).accepted)
    def test_001_complete_replays(self):
        self.assertTrue(verify(self.full,self.parent).accepted)
    def test_002_budget_replays(self):
        self.assertTrue(verify(self.budget,self.parent).accepted)
    def test_003_complete_has_677_paths(self):
        self.assertEqual(len(self.full['placements']),677)
    def test_004_full_exclusion_48(self):
        self.assertEqual(len(self.full['newly_excluded_paths']),48)
    def test_005_parent_sha_matches(self):
        self.assertEqual(sha(self.parent),self.full['parent_w14_main_sha256'])
    def test_006_budget_is_not_full(self):
        self.assertFalse(self.budget['retained_dictionary_exhausted'])
    def test_007_result_is_not_global(self):
        self.assertIs(self.full['general_moser_optimum_proved'],False)
    def test_008_reproducible_source(self):
        self.assertEqual(issue(self.full['source'],self.parent),self.full)
    def test_009_false_lean_claim_rejected(self):
        self.false(lambda c:c.__setitem__('lean_machine_checked',True))
    def test_010_false_optimum_claim_rejected(self):
        self.false(lambda c:c.__setitem__('general_moser_optimum_proved',True))
    def test_011_false_full_liftability_claim_rejected(self):
        self.false(lambda c:c.__setitem__('all_kept_paths_proven_liftable',True))
    def test_012_false_native_CAD_claim_rejected(self):
        self.false(lambda c:c.__setitem__('native_m15_m21_checked',True))
    def test_013_new_excluded_path_removed_rejected(self):
        self.false(lambda c:c['newly_excluded_paths'].pop())
    def test_014_dual_minimum_forged_rejected(self):
        self.false(lambda c:c['newly_excluded_paths'][0].__setitem__('dual_minimum_exact','999'))
    def test_015_source_redistributed_weight_rejected(self):
        self.false(lambda c:c['source'].__setitem__('joint_dual_weight_01','1'))
    def test_016_source_rehash_not_proof(self):
        def mutate(c):
            c['source']['joint_dual_weight_01']='1'
            c['source_sha256']=sha(c['source'])
        self.false(mutate)
    def test_017_area_forged_rejected(self):
        self.false(lambda c:c.__setitem__('area_exact','1'))
    def test_018_polygon_forged_rejected(self):
        self.false(lambda c:c['polygon'][0].__setitem__(0,'0'))
    def test_019_reordered_kept_path_rejected(self):
        self.false(lambda c:c['retained_indices'].reverse())
    def test_020_missing_placement_rejected(self):
        self.false(lambda c:c['placements'].pop())
    def test_021_translation_forged_rejected(self):
        self.false(lambda c:c['placements'][0]['translation_knots'][0].__setitem__(0,'3'))
    def test_022_tilted_angle_forged_rejected(self):
        self.false(lambda c:c['placements'][0].__setitem__('angle_cell_index',64))
    def test_023_parent_tampered_rejected(self):
        p=copy.deepcopy(self.parent)
        p['polygon'][0][0]='0'
        self.assertFalse(verify(self.full,p).accepted)
    def test_024_budget_as_full_rejected(self):
        c=copy.deepcopy(self.budget)
        c['retained_dictionary_exhausted']=True
        self.assertFalse(verify(c,self.parent).accepted)
    def test_025_extra_unknown_receipt_field_rejected(self):
        self.false(lambda c:c.__setitem__('global_moser_theorem',True))

if __name__=='__main__':unittest.main()
