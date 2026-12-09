"""W18 producer/checker separation, mutation drills, and original gate controls."""
from __future__ import annotations
from pathlib import Path
import sys,copy,json,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from eml_t2a.agpm.moser_w18_checker import verify
from eml_t2a.agpm.moser_w16_checker import digest
from eml_t2a.agpm import moser_w18_prover as prod,moser_w18_core as core
from w18_parent_gate import check_selected_cells

V16=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf8'))
V17=json.loads((ROOT/'evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json').read_text('utf8'))
V18=json.loads((ROOT/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json').read_text('utf8'))
CERT=V18['profiles'][0]['certificate']

class Integration(unittest.TestCase):
    def test_source_receipts_complete(self):
        self.assertEqual(len(V18['profiles']),2)
        self.assertEqual(CERT['source_paths_transferred'],677)
    def test_parent_sha16(self):self.assertEqual(digest(V16),core.PARENT_W16_REPLAY_SHA)
    def test_parent_sha17(self):self.assertEqual(digest(V17),core.PARENT_W17_REPLAY_SHA)
    def test_replay_canonical_cert(self):
        for row in V18['profiles']:
            v=verify(row['certificate'],V16)
            self.assertTrue(v.accepted,v.detail)
            self.assertEqual(row['check'],{'accepted':True,'verdict':v.verdict,'detail':v.detail})
    def test_reproduce_cert(self):
        a=prod.produce(CERT['source'],CERT['parent_w17_certificate'],CERT['parent_w17_main_sha256'])
        self.assertEqual(a,CERT)
    def test_no_unconditional_scope(self):
        self.assertFalse(CERT['scope_guards']['w15_parent_replayed_inside_receipt'])
        self.assertFalse(CERT['scope_guards']['competitive_moser_world_record'])
    def test_cannot_claim_40_prefix_full(self):
        self.assertNotEqual(V18['profiles'][1]['certificate']['source_paths_transferred'],677)
    def test_parent_full_pin(self):self.assertEqual(CERT['parent_w17_main_sha256'],core.PARENT_MAIN_SHA['complete_directional_mesh_tubes'])
    def test_source_has_no_float(self):self.assertEqual(CERT['source']['rounding_halfwidth'],'1/8')
    def test_qualified_gain(self):self.assertIn('CONDITIONAL',CERT['claim'])

# Direct mutation drills. Every forged certificate must be rejected by the
# independent W18 checker without consulting the W18 producer.
MUTATIONS={
 'parent17_hash':lambda x:x.update(parent_w17_main_sha256='0'*64),
 'parent17_replay':lambda x:x.update(parent_w17_replay_sha256='0'*64),
 'parent16_hash':lambda x:x.update(parent_w16_replay_sha256='0'*64),
 'source_sha':lambda x:x.update(source_sha256='0'*64),
 'parent17_wrong_area':lambda x:x['parent_w17_certificate'].update(new_area_exact='1'),
 'parent17_wrong_paths':lambda x:x['parent_w17_certificate'].update(transferred_paths_count=40),
 'parent17_wrong_scope':lambda x:x['parent_w17_certificate']['scope_guards'].update(global_moser_optimum_proved=True),
 'source_wrong_policy':lambda x:x['source'].update(rotation_policy='E2_ALLOWED'),
 'source_wrong_budget':lambda x:x['source'].update(max_source_paths=40),
 'source_wrong_precision':lambda x:x['source'].update(upper_grid_bits=12),
 'source_wrong_halfwidth':lambda x:x['source'].update(rounding_halfwidth='1/16'),
 'missing_cell':lambda x:x['angle_subset'].pop(),
 'mirror_hand':lambda x:x['angle_subset'][0].__setitem__(3,-1),
 'different_center':lambda x:x['angle_subset'][1].__setitem__(1,'1'),
 'fake_histogram':lambda x:x['w15_original_full_usage'].update({'8':171}),
 'fake_prefix_histogram':lambda x:x['w15_original_prefix40_usage'].update({'0':34}),
 'fake_gain':lambda x:x.update(area_improvement_exact='999'),
 'fake_polygon':lambda x:x['new_polygon'][0].__setitem__(0,'999'),
 'fake_area':lambda x:x.update(new_area_exact='1'),
 'fake_old_area':lambda x:x.update(old_area_exact='1'),
 'fake_grid_index':lambda x:x['facet_bounds'][0].update(grid_numerator=1),
 'fake_l1_bound':lambda x:x['facet_bounds'][0].update(angle_l1_upper_exact='0'),
 'fake_chord_bound':lambda x:x['facet_bounds'][2].update(chord_norm_upper_exact='9'),
 'fake_saving':lambda x:x['facet_bounds'][2].update(support_saving_exact='0'),
 'fake_new_rhs':lambda x:x['facet_bounds'][0].update(new_rhs_exact='0'),
 'fake_witness_cell':lambda x:x['facet_bounds'][0]['previous_grid_counterexample'].update(cell_index=999),
 'fake_witness_t':lambda x:x['facet_bounds'][0]['previous_grid_counterexample'].update(parameter_exact='8'),
 'fake_witness_sign':lambda x:x['facet_bounds'][0]['previous_grid_counterexample'].update(sign_x=0),
 'fake_witness_gap':lambda x:x['facet_bounds'][0]['previous_grid_counterexample'].update(negative_gap_exact='1'),
 'fake_full_path_count':lambda x:x.update(source_paths_transferred=1089),
 'fake_claim':lambda x:x.update(claim='PROVED_MOSER_OPTIMUM'),
 'fake_lean':lambda x:x['scope_guards'].update(lean_coq_checked=True),
 'fake_parent_gate':lambda x:x['scope_guards'].update(w15_angle_histogram_checked_by_windows_parent_gate=True),
 'extra_schema':lambda x:x.update(forged=True),
}
for name,mutator in MUTATIONS.items():
    def t(self,fn=mutator,kind=name):
        x=copy.deepcopy(CERT);fn(x)
        status=verify(x,V16)
        self.assertFalse(status.accepted,kind+': '+status.detail)
    setattr(Integration,'test_mutation_'+name,t)

class AngleParentGateModel(unittest.TestCase):
    @staticmethod
    def fake_w15():
        kept=V16['profiles'][0]['certificate']['retained_indices']
        first=[0]*33+[8]*6+[16]
        rest=[0]*(495-33)+[8]*(170-6)+[16]*(6-1)+[24]*6
        selected=first+rest
        assert len(selected)==677
        cells=[['0','1/65536',1] for _ in range(65)]
        for i,t,h,hand in core.ANGLE_CELLS:cells[i]=[str(t),str(h),hand]
        return {'schema':'agpm-moser-w15-reference-replay-v1','profiles':[
          {'certificate':{'examined_retained_paths':677,'retained_dictionary_exhausted':True,
                          'retained_indices':kept,
                          'angle_cells':copy.deepcopy(cells),
                          'placements':[{'path_index':kept[i],'angle_cell_index':k} for i,k in enumerate(selected)]}},
          {'certificate':{'examined_retained_paths':40,'retained_dictionary_exhausted':False,
                          'retained_indices':kept,
                          'angle_cells':copy.deepcopy(cells),
                          'placements':[{'path_index':kept[i],'angle_cell_index':k} for i,k in enumerate(first)]}}]}
    def test_synthetic_original_subset_gate_accepts(self):
        self.assertTrue(check_selected_cells(self.fake_w15(),V16))
    def test_synthetic_gate_rejects_new_angle(self):
        x=self.fake_w15();x['profiles'][0]['certificate']['placements'][1]['angle_cell_index']=64
        with self.assertRaises(RuntimeError):check_selected_cells(x,V16)
    def test_synthetic_gate_rejects_prefix_mismatch(self):
        x=self.fake_w15();x['profiles'][1]['certificate']['placements'][0]['angle_cell_index']=8
        with self.assertRaises(RuntimeError):check_selected_cells(x,V16)
    def test_synthetic_gate_rejects_forged_cell_center(self):
        x=self.fake_w15();x['profiles'][0]['certificate']['angle_cells'][8][0]='1'
        with self.assertRaises(RuntimeError):check_selected_cells(x,V16)
    def test_synthetic_gate_rejects_missing_paths(self):
        x=self.fake_w15();x['profiles'][0]['certificate']['placements'].pop()
        with self.assertRaises(RuntimeError):check_selected_cells(x,V16)
    def test_synthetic_gate_rejects_bad_w16_universe(self):
        x=self.fake_w15();p=copy.deepcopy(V16)
        p['profiles'][0]['certificate']['retained_indices'][0]=999
        with self.assertRaises(RuntimeError):check_selected_cells(x,p)

if __name__=='__main__':unittest.main()
