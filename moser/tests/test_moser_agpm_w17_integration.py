"""Producer-independent full exact verifier + adversarial receipt rejection."""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction as Q
import json,copy,unittest
from eml_t2a.agpm import moser_w17_prover as gen,moser_w17_checker as chk
from eml_t2a.agpm.moser_w16_checker import digest,verify as v16verify

ROOT=Path(__file__).resolve().parents[1]
SRC=json.loads((ROOT/'examples/agpm_moser_w17_directional_cases.json').read_text())
W16=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text())

class W17Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main=gen.produce(SRC['cases'][0],W16)
        cls.partial=gen.produce(SRC['cases'][1],W16)

    def test_original_w16_receipt_pin(self):
        self.assertEqual(digest(W16),chk.P16)

    def test_original_w16_main_verified(self):
        self.assertTrue(v16verify(W16['profiles'][0]['certificate']).accepted)

    def test_main_conditional(self):
        v=chk.verify(self.main,W16)
        self.assertTrue(v.accepted,v.detail)
        self.assertIn('CONDITIONAL',v.verdict)
        self.assertEqual(self.main['transferred_paths_count'],677)

    def test_prefix_conditional(self):
        v=chk.verify(self.partial,W16)
        self.assertTrue(v.accepted,v.detail)
        self.assertEqual(self.partial['transferred_paths_count'],40)

    def test_fine_area_exact(self):
        self.assertEqual(self.main['new_area_exact'],
             '32137833170313494029941386192311/10727884622640191943313887068160')

    def test_wrong_W16_parent_rejected(self):
        bad=copy.deepcopy(W16)
        bad['profiles'][0]['certificate']['retained_indices'][-1]+=1
        self.assertFalse(chk.verify(self.main,bad).accepted)

    def test_missing_W16_parent_rejected(self):
        self.assertFalse(chk.verify(self.main,{}).accepted)

    def test_not_falsely_formalized(self):
        self.assertFalse(self.main['scope_guards']['lean_coq_checked'])
        self.assertFalse(self.main['scope_guards']['global_moser_optimum_proved'])

    def test_source_schema(self):
        self.assertEqual(len(SRC['cases']),2)

    def test_deterministic_main(self):
        self.assertEqual(digest(self.main),digest(gen.produce(SRC['cases'][0],W16)))

    def test_not_misleading_budget(self):
        self.assertEqual(self.partial['outcome'],'CONDITIONAL_W17_BUDGETED_SOURCE_PREFIX')
        self.assertNotEqual(self.partial['transferred_paths_count'],677)

# Each mutation must be rejected by the independent W17 checker, not producer.
MUTATIONS = [
('promote_optimal',lambda x:x['scope_guards'].__setitem__('global_moser_optimum_proved',True)),
('promote_formal',lambda x:x['scope_guards'].__setitem__('lean_coq_checked',True)),
('promote_native',lambda x:x['scope_guards'].__setitem__('native_m15_m24_checker_invoked',True)),
('promote_parent',lambda x:x['scope_guards'].__setitem__('w15_parent_replayed_by_this_certificate',True)),
('promote_allangles',lambda x:x['scope_guards'].__setitem__('all_angle_positions_exhausted',True)),
('promote_competitive',lambda x:x['scope_guards'].__setitem__('competitive_new_moser_bound_proved',True)),
('promote_tie',lambda x:x['scope_guards'].__setitem__('deterministic_rounding_tiebreak_proved',True)),
('wrong_note',lambda x:x.__setitem__('note','verified all Moser curves')),
('wrong_source_hash',lambda x:x.__setitem__('source_sha256','0'*64)),
('wrong_parent15',lambda x:x.__setitem__('parent_w15_receipt_sha256','0'*64)),
('wrong_parent16',lambda x:x.__setitem__('parent_w16_receipt_sha256','0'*64)),
('change_parent_commit',lambda x:x.__setitem__('parent_w16_commit','0'*40)),
('source_error_policy',lambda x:x['source'].__setitem__('new_error_policy','UNROTATED_L1_INVALID')),
('source_rounding',lambda x:x['source'].__setitem__('rounding_halfwidth','1/16')),
('source_step',lambda x:x['source'].__setitem__('grid_step','1/8')),
('source_budget',lambda x:x['source'].__setitem__('max_liftable_paths',40)),
('source_precision',lambda x:x['source'].__setitem__('norm_grid_bits',0)),
('norm0',lambda x:x['facet_normals'][0].__setitem__(0,'1')),
('scale0',lambda x:x['rational_norm_bounds'][0].__setitem__('scale',1)),
('sqrt2_under',lambda x:x.__setitem__('sqrt2_integer_upper',1)),
('sqrt2_scale',lambda x:x.__setitem__('sqrt2_scale',1)),
('sqrt2_string',lambda x:x.__setitem__('sqrt2_upper_exact','1')),
('beta_under',lambda x:x['rational_norm_bounds'][3].__setitem__('integer_upper',1)),
('oldpad',lambda x:x['rational_norm_bounds'][0].__setitem__('old_padding_exact','0')),
('newpad',lambda x:x['rational_norm_bounds'][3].__setitem__('new_padding_exact','0')),
('delta',lambda x:x['rational_norm_bounds'][0].__setitem__('facet_saving_exact','1')),
('rhsmoved',lambda x:x['new_rhs_exact'].__setitem__(7,'0')),
('missing_facet',lambda x:x['rational_norm_bounds'].pop()),
('missing_index',lambda x:x['transferred_path_indices'].pop()),
('fabricated_index',lambda x:x['transferred_path_indices'].__setitem__(0,1088)),
('area_zero',lambda x:x.__setitem__('new_area_exact','0')),
('area_improvement',lambda x:x.__setitem__('area_improvement_exact','10')),
('polygon_vertex',lambda x:x['new_polygon'][0].__setitem__(0,'0')),
('missing_field',lambda x:x.pop('note')),
('extra_field',lambda x:x.__setitem__('moser_proved',True)),
('unsupported_both',lambda x:x['source'].__setitem__('orientation_group','E2')),
('claim_w16',lambda x:x['scope_guards'].__setitem__('w16_rounded_path_classification_rebuilt',False)),
('replace_witness_policy',lambda x:x.__setitem__('inherited_motion_policy','NEW_WITNESSES')),
('bool_count',lambda x:x.__setitem__('transferred_paths_count',True)),
]
for tag,edit in MUTATIONS:
    def run_mutation(self,action=edit):
        x=copy.deepcopy(self.main)
        action(x)
        v=chk.verify(x,W16)
        self.assertFalse(v.accepted,f'forged proof incorrectly accepted: {v.detail}')
    setattr(W17Integration,'test_reject_'+tag,run_mutation)

if __name__=='__main__':unittest.main()
