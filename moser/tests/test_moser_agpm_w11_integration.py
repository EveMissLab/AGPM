"""W11 independent receipts, adversarial mutations, and M15-source ABI tests."""
from __future__ import annotations
from unittest import TestCase
from fractions import Fraction as Q
import copy,json,sys
from pathlib import Path
from eml_t2a.agpm import moser_w11_prover as p
from eml_t2a.agpm import moser_w11_checker as v
from eml_t2a.agpm import moser_w11_core as c

ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'examples/agpm_moser_w11_exact_quadratic_cases.json').read_text('utf8'))['cases']

class W11Integration(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.complete=p.issue(CASES[0])
        cls.partial=p.issue(CASES[1])

    def reject(self,mutator):
        altered=copy.deepcopy(self.complete)
        mutator(altered)
        self.assertFalse(v.verify(altered).accepted)

    def test_001_full_accepted(self):self.assertTrue(v.verify(self.complete).accepted)
    def test_002_partial_accepted(self):self.assertTrue(v.verify(self.partial).accepted)
    def test_003_full_outcome(self):self.assertEqual(v.verify(self.complete).verdict,'CERTIFIED_W11_EXTENDED_SE2_QUADRATIC_FINITE_NET')
    def test_004_partial_outcome(self):self.assertEqual(v.verify(self.partial).verdict,'CERTIFIED_W11_QUADRATIC_BUDGETED_PREFIX')
    def test_005_count(self):self.assertEqual(self.complete['examined_paths'],1089)
    def test_006_parent_digest(self):self.assertEqual(self.complete['parent_w10_replay_sha256'],c.PARENT_SHA)
    def test_007_area_exact(self):self.assertEqual(self.complete['new_area_exact'],str(c.solve(87,40,False)['area']))
    def test_008_budget_no_exhaustion(self):self.assertFalse(self.partial['dictionary_exhausted'])
    def test_009_budget_no_next_probe(self):self.assertIsNone(self.partial['next_erosion_envelope_probe'])
    def test_010_native_m15_not_claimed(self):self.assertIs(self.complete['m15_native_checker_invoked'],False)
    def test_011_reject_schema(self):self.reject(lambda x:x.update(schema='fake'))
    def test_012_reject_extra_field(self):self.reject(lambda x:x.update(proved=True))
    def test_013_reject_parent(self):self.reject(lambda x:x.update(parent_w10_replay_sha256='0'*64))
    def test_014_reject_forged_source_sha(self):self.reject(lambda x:x.update(source_sha256='0'*64))
    def test_015_reject_source_budget(self):self.reject(lambda x:x['source'].update(max_paths=100))
    def test_016_reject_cell_radius(self):self.reject(lambda x:x['angle_cells'][32].__setitem__(1,'1/2'))
    def test_017_reject_cell_reflection(self):self.reject(lambda x:x['angle_cells'][40].__setitem__(2,-1))
    def test_018_reject_facet(self):self.reject(lambda x:x['facet_normals_exact'][0].__setitem__(0,'1'))
    def test_019_reject_rhs(self):self.reject(lambda x:x['new_support_rhs_exact'].__setitem__(0,'0'))
    def test_020_reject_area(self):self.reject(lambda x:x.update(new_area_exact='1'))
    def test_021_reject_old_area(self):self.reject(lambda x:x.update(baseline_area_exact='2'))
    def test_022_reject_usage(self):self.reject(lambda x:x.update(new_angle_usage=9999))
    def test_023_reject_coverage_count(self):self.reject(lambda x:x.update(examined_paths=1088))
    def test_024_reject_omit_path(self):self.reject(lambda x:x['placements'].pop())
    def test_025_reject_path_order(self):self.reject(lambda x:x['placements'][0].update(path_index=1))
    def test_026_reject_translation(self):self.reject(lambda x:x['placements'][0].update(translation=['100','0']))
    def test_027_reject_angle_choice(self):self.reject(lambda x:x['placements'][0].update(angle_cell_index=60))
    def test_028_reject_min_slack(self):self.reject(lambda x:x['placements'][0].update(envelope_min_slack_exact='999'))
    def test_029_reject_last_path(self):self.reject(lambda x:x['placements'][-1].update(path_index=0))
    def test_030_reject_next_probe(self):self.reject(lambda x:x['next_erosion_envelope_probe'].update(first_envelope_catalog_gap_path_index=42))
    def test_031_reject_true_global_proof(self):self.reject(lambda x:x.update(global_moser_optimum_proved=True))
    def test_032_reject_true_lean(self):self.reject(lambda x:x.update(lean_machine_checked=True))
    def test_033_reject_true_m15(self):self.reject(lambda x:x.update(m15_native_checker_invoked=True))
    def test_034_reject_true_rotation_exhaustion(self):self.reject(lambda x:x.update(complete_angle_search_proved=True))
    def test_035_reject_wrong_note(self):self.reject(lambda x:x.update(note='all curves solved'))
    def test_036_reject_false_quadratic(self):self.reject(lambda x:x.update(whole_interval_exact_quadratic_checked=False))
    def test_037_reject_bool_int_source(self):self.reject(lambda x:x['source'].update(max_paths=True))
    def test_038_bad_parent_generator(self):
        bad=copy.deepcopy(CASES[0]);bad['parent_w10_replay_sha256']='0'*64
        with self.assertRaises(ValueError):p.issue(bad)
    def test_039_wrong_probe_generator(self):
        bad=copy.deepcopy(CASES[1]);bad['probe_next_erosion']=True
        with self.assertRaises(ValueError):p.issue(bad)
    def test_040_bad_budget_generator(self):
        bad=copy.deepcopy(CASES[0]);bad['max_paths']=0
        with self.assertRaises(ValueError):p.issue(bad)
    def test_041_m15_source_bridge(self):
        scripts=ROOT/'scripts';sys.path.insert(0,str(scripts))
        from check_moser_w11_m15_optional import build_m15_sources
        ref={'profiles':[{'certificate':self.complete}]}
        sources=build_m15_sources(ref,limit=3)
        self.assertGreaterEqual(len(sources),1)
        for obj in sources:
            self.assertEqual(obj['schema'],'agpm-m15-univariate-source-v1')
            self.assertEqual(obj['quantifier'],'FORALL')
            self.assertEqual(obj['atoms'][0]['relation'],'<=')
            self.assertEqual(len(obj['atoms'][0]['coeffs']),3)
    def test_042_quadratic_coeff_normalized_source(self):
        self.assertEqual(v.poly_peak((Q(-1),Q(0),Q(1)),Q(-1),Q(1)),Q(0))
    def test_043_source_unique(self):self.assertNotEqual(CASES[0]['id'],CASES[1]['id'])
    def test_044_replay_json_roundtrip(self):self.assertEqual(v.verify(json.loads(json.dumps(self.complete))).accepted,True)
    def test_045_digest_determinism(self):self.assertEqual(c.digest(self.complete),c.digest(copy.deepcopy(self.complete)))
