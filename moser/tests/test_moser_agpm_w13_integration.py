"""W13 independent full-source replay and adversarial certificate mutations."""
from __future__ import annotations
import unittest,copy,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w13_checker as chk,moser_w13_prover as producer
from eml_t2a.agpm.moser_w12_checker import verify as verify12

class W13Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        obj=json.loads((ROOT/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.main=obj['profiles'][0]['certificate']
        cls.budget=obj['profiles'][1]['certificate']
        cls.receipt=obj
    def test_001_main_replay(self):
        self.assertTrue(chk.verify(self.main).accepted)
    def test_002_budget_replay(self):
        self.assertTrue(chk.verify(self.budget).accepted)
        self.assertFalse(self.budget['dictionary_exhausted'])
    def test_003_reference_digest(self):
        self.assertEqual(chk.sha(self.receipt),
            'a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1')
    def test_004_parent_same_replay(self):
        import importlib.util
        p=ROOT/'scripts/w13_parent_gate.py'
        sp=importlib.util.spec_from_file_location('w13_parent_gate_test',p)
        mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
        self.assertTrue(mod.check_parent())
    def test_005_pinned_main_parent(self):
        obj=json.loads((ROOT/'evidence/AGPM_MOSER_W12_REFERENCE_REPLAY.json').read_text('utf8'))
        self.assertTrue(verify12(obj['profiles'][0]['certificate']).accepted)
        self.assertEqual(chk.sha(obj['profiles'][0]['certificate']),chk.PARENT_MAIN_SHA)
    def test_006_source_producer_prefix_deterministic(self):
        src=self.budget['source']
        doc=producer.issue(src)
        self.assertEqual(chk.sha(doc),chk.sha(self.budget))
    def test_007_area_decreases(self):
        from fractions import Fraction as F
        self.assertGreater(F(self.main['old_area_exact']),F(self.main['new_area_exact']))
    def test_008_full_dictionary(self):
        self.assertEqual(self.main['examined_paths'],1089)
        self.assertEqual(self.main['new_angle_placements'],16)
        self.assertEqual(sum(self.main['used_angle_counts']),1089)
    def test_009_reject_extra_field(self):
        x=copy.deepcopy(self.budget);x['proven_by_lean']=True
        self.assertFalse(chk.verify(x).accepted)
    def test_010_reject_false_global_claim(self):
        x=copy.deepcopy(self.budget);x['global_moser_optimum_proved']=True
        self.assertFalse(chk.verify(x).accepted)
    def test_011_reject_m15_claim(self):
        x=copy.deepcopy(self.budget);x['native_m15_m18_checker_invoked']=True
        self.assertFalse(chk.verify(x).accepted)
    def test_012_reject_parent_digest(self):
        x=copy.deepcopy(self.budget);x['parent_w12_replay_sha256']='f'*64
        self.assertFalse(chk.verify(x).accepted)
    def test_013_reject_parent_source_forgery(self):
        x=copy.deepcopy(self.budget);x['source']['parent_w12_commit']='a'*40
        x['source_sha256']=chk.sha(x['source'])
        self.assertFalse(chk.verify(x).accepted)
    def test_014_reject_area(self):
        x=copy.deepcopy(self.budget);x['new_area_exact']=x['old_area_exact']
        self.assertFalse(chk.verify(x).accepted)
    def test_015_reject_angle_catalog(self):
        x=copy.deepcopy(self.budget);x['angle_cells'][64][0]='1/2'
        self.assertFalse(chk.verify(x).accepted)
    def test_016_reject_missing_path(self):
        x=copy.deepcopy(self.budget);x['placements'].pop()
        self.assertFalse(chk.verify(x).accepted)
    def test_017_reject_duplicate_path(self):
        x=copy.deepcopy(self.budget);x['placements'][1]['path_index']=0
        self.assertFalse(chk.verify(x).accepted)
    def test_018_reject_knot_count(self):
        x=copy.deepcopy(self.budget);x['placements'][0]['translation_knots'].pop()
        self.assertFalse(chk.verify(x).accepted)
    def test_019_reject_invalid_midpoint_move(self):
        x=copy.deepcopy(self.budget);x['placements'][0]['translation_knots'][1][0]='100'
        self.assertFalse(chk.verify(x).accepted)
    def test_020_reject_decimal_movement(self):
        x=copy.deepcopy(self.budget);x['placements'][0]['translation_knots'][0][0]='1.0'
        self.assertFalse(chk.verify(x).accepted)
    def test_021_reject_false_exhaustion(self):
        x=copy.deepcopy(self.budget);x['dictionary_exhausted']=True
        self.assertFalse(chk.verify(x).accepted)
    def test_022_reject_reflection(self):
        x=copy.deepcopy(self.budget);x['angle_cells'][0][2]=-1
        self.assertFalse(chk.verify(x).accepted)
    def test_023_reject_wrong_facets(self):
        x=copy.deepcopy(self.budget);x['facet_rhs'][0]='1'
        self.assertFalse(chk.verify(x).accepted)
    def test_024_reject_wrong_counts(self):
        x=copy.deepcopy(self.budget);x['nonconstant_piecewise_placements']=0
        self.assertFalse(chk.verify(x).accepted)
    def test_025_reject_bad_last_path(self):
        x=copy.deepcopy(self.main);x['placements'][-1]['translation_knots'][2][1]='999'
        self.assertFalse(chk.verify(x).accepted)
    def test_026_reject_budget_claim_full(self):
        x=copy.deepcopy(self.budget);x['outcome']='CERTIFIED_W13_PIECEWISE_SE2_FINITE_NET'
        self.assertFalse(chk.verify(x).accepted)
    def test_027_reject_altered_bound(self):
        x=copy.deepcopy(self.budget);x['source']['target_step']=137
        x['source_sha256']=chk.sha(x['source'])
        self.assertFalse(chk.verify(x).accepted)
    def test_028_reject_rational_leak_bool(self):
        x=copy.deepcopy(self.budget);x['placements'][0]['angle_cell_index']=True
        self.assertFalse(chk.verify(x).accepted)

if __name__=='__main__':unittest.main()
