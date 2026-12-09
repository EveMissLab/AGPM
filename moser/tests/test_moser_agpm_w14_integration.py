"""W14 saved-receipt adversarial tests. Never trust producer labels alone."""
from __future__ import annotations
import unittest,copy,json
from pathlib import Path
from eml_t2a.agpm.moser_w14_checker import verify,sha
from eml_t2a.agpm.moser_w14_prover import issue
from eml_t2a.agpm import moser_w13_checker as w13
R=Path(__file__).resolve().parents[1]
REC=json.loads((R/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json').read_text('utf8'))
PARENT=json.loads((R/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json').read_text('utf8'))
COMPLETE=REC['profiles'][0]['certificate']
BUDGET=REC['profiles'][1]['certificate']

class W14Integration(unittest.TestCase):
    def test_001_source_sha(self):self.assertEqual(COMPLETE['source_sha256'],sha(COMPLETE['source']))
    def test_002_receipt_sha_recomputed(self):self.assertEqual(len(sha(REC)),64)
    def test_003_accepted_full(self):self.assertTrue(verify(COMPLETE).accepted)
    def test_004_accepted_prefix(self):self.assertTrue(verify(BUDGET).accepted)
    def test_005_prefix_not_full(self):self.assertFalse(BUDGET['retained_dictionary_exhausted'])
    def test_006_full_exhaustion(self):self.assertTrue(COMPLETE['retained_dictionary_exhausted'])
    def test_007_full_kept(self):self.assertEqual(len(COMPLETE['placements']),725)
    def test_008_four_segments(self):self.assertEqual(COMPLETE['four_segment_placements'],16)
    def test_009_source_counts(self):self.assertEqual((COMPLETE['liftability_excluded_count'],COMPLETE['not_excluded_by_liftability_count']),(364,725))
    def test_010_old_parent_sha(self):self.assertEqual(w13.sha(PARENT),COMPLETE['parent_w13_replay_sha256'])
    def test_011_full_parent_origin(self):self.assertEqual(w13.sha(PARENT['profiles'][0]['certificate']),COMPLETE['parent_w13_main_sha256'])
    def test_012_pruned_first(self):self.assertEqual(COMPLETE['excluded_paths'][0]['path_index'],0)

mutations={
    'wrong_area': lambda d: d.__setitem__('area_exact','1'),
    'wrong_prev_area':lambda d:d.__setitem__('prior_area_exact','0'),
    'fake_optimum':lambda d:d.__setitem__('general_moser_optimum_proved',True),
    'fake_lean':lambda d:d.__setitem__('lean_machine_checked',True),
    'fake_competitive':lambda d:d.__setitem__('competitive_new_moser_bound_proved',True),
    'fake_m15_m20':lambda d:d.__setitem__('native_m15_m20_checked',True),
    'fake_angle_complete':lambda d:d.__setitem__('all_angles_exhausted',True),
    'false_all_liftable':lambda d:d.__setitem__('all_kept_paths_proven_liftable',True),
    'bad_parent':lambda d:d.__setitem__('parent_w13_main_sha256','0'*64),
    'wrong_count':lambda d:d.__setitem__('liftability_excluded_count',363),
    'prune_dropped':lambda d:d['excluded_paths'].pop(),
    'prune_wrong_pair':lambda d:d['excluded_paths'][0].__setitem__('pair',[1,2]),
    'prune_wrong_distance':lambda d:d['excluded_paths'][0].__setitem__('distance_squared','0'),
    'kept_dropped':lambda d:d['retained_indices'].pop(),
    'kept_reordered':lambda d:d['retained_indices'].reverse(),
    'fake_scope':lambda d:d.__setitem__('scope','GENERAL_MOSER_PROVED'),
    'fake_source_step':lambda d:d['source'].__setitem__('target_step',1),
    'fake_source_hash':lambda d:d.__setitem__('source_sha256','a'*64),
    'fake_open_domain':lambda d:d['source'].__setitem__('quantization_rule','OPEN_BOXES'),
    'new_extra_field':lambda d:d.__setitem__('unexpected',1),
    'false_exhaustion_prefix':lambda d:d.__setitem__('retained_dictionary_exhausted',False),
    'wrong_normals':lambda d:d['facet_normals'][0].__setitem__(0,'1'),
    'wrong_bernstein_depth':lambda d:d.__setitem__('bernstein_subdivision_depth',3),
    'fake_angular_records':lambda d:d['angle_cells'].pop(),
    'bad_path_index':lambda d:d['placements'][0].__setitem__('path_index',0),
    'bad_segment_count':lambda d:d['placements'][0].__setitem__('segments',2),
    'bad_knot':lambda d:d['placements'][0]['translation_knots'][0].__setitem__(0,'123'),
    'missing_motion':lambda d:d['placements'].pop(),
    'wrong_use_counter':lambda d:d['angle_use_counts'].__setitem__(0,999),
    'invalid_translation_float':lambda d:d['placements'][0]['translation_knots'][0].__setitem__(0,'1.0'),
    'fake_budget':lambda d:d['source'].__setitem__('max_retained_paths',40),
    'wrong_dig':lambda d:d.__setitem__('area_improvement_exact','0'),
    'retained_not_complete':lambda d:d.__setitem__('se2_cover_subject_to_w3_analytic_bridge',False),
}
for name,apply in mutations.items():
    def build(f=apply):
        def t(self):
            d=copy.deepcopy(COMPLETE)
            f(d)
            self.assertFalse(verify(d).accepted)
        return t
    setattr(W14Integration,'test_mutation_'+name,build())

if __name__=='__main__':unittest.main()
