"""W19 producer-free acceptance and adversarial falsification tests."""
from __future__ import annotations
import copy,json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w19_checker import verify,rank_schedule
from eml_t2a.agpm.moser_w16_checker import digest

class W19Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r16=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.r18=json.loads((ROOT/'evidence/AGPM_MOSER_W18_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.r19=json.loads((ROOT/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.full=cls.r19['profiles'][0]['certificate']
        cls.partial=cls.r19['profiles'][1]['certificate']

    def test_full_producer_free_verification(self):
        r=verify(self.full,self.r16,self.r18)
        self.assertTrue(r.accepted,r.detail)
        self.assertEqual(r.verdict,'ACCEPTED_CONDITIONAL_PROOF_BOTTLENECK_ATLAS')

    def test_prefix_producer_free_verification(self):
        r=verify(self.partial,self.r16,self.r18)
        self.assertTrue(r.accepted,r.detail)

    def test_exact_digest_of_local_receipt(self):
        self.assertEqual(digest(self.r19),'26af29b5860ce16201a8353a077522d3877f5c4c8f368d8a65d1aecf8ddb54fd')

    def test_source_canonical_id(self):
        self.assertEqual(self.full['source']['id'],'complete_677_proof_bottleneck_atlas')
        self.assertEqual(self.partial['source']['id'],'budget_40_proof_bottleneck_atlas')

    def reject(self,field,value):
        r=copy.deepcopy(self.full)
        r[field]=value
        self.assertFalse(verify(r,self.r16,self.r18).accepted)

    def test_forged_new_area_claim(self):
        self.reject('new_container_area_exact','1/4')

    def test_forged_optimum(self):
        c=copy.deepcopy(self.full);c['scope_guards']['new_moser_optimum_proved']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_reassignment_feasibility(self):
        c=copy.deepcopy(self.full);c['scope_guards']['advisory_actions_are_feasible_placements']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_promote_parent_replay(self):
        c=copy.deepcopy(self.full);c['scope_guards']['w15_original_replayed_inside_receipt']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_fake_lean(self):
        c=copy.deepcopy(self.full);c['scope_guards']['lean_coq_checked']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_wrong_parent_hash(self):
        c=copy.deepcopy(self.full);c['parent_w18_main_sha256']='0'*64
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_extra_schema_field(self):
        c=copy.deepcopy(self.full);c['proof_completed']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_reordered_path(self):
        c=copy.deepcopy(self.full)
        c['path_atlas'][0],c['path_atlas'][1]=c['path_atlas'][1],c['path_atlas'][0]
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_missing_path(self):
        c=copy.deepcopy(self.full);c['path_atlas'].pop()
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_cell(self):
        c=copy.deepcopy(self.full);c['path_atlas'][0]['angle_cell_index']=24
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_facet_mask(self):
        c=copy.deepcopy(self.full);c['path_atlas'][0]['facet_potential_mask']=255
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_local_upper(self):
        c=copy.deepcopy(self.full);r=c['facet_grid_bounds'][0]['cells'][0]
        r['local_numerator']-=1;r['local_bound_exact']=str(F(r['local_numerator'],1<<20))
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_negative_witness(self):
        c=copy.deepcopy(self.full);c['facet_grid_bounds'][0]['cells'][0]['previous_grid_counterexample']['negative_gap_exact']='0'
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_binding_cell(self):
        c=copy.deepcopy(self.full);c['facet_grid_bounds'][0]['binding_cells']=[0]
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_cost_proxy(self):
        c=copy.deepcopy(self.full);c['cost_proxy']['local_cell_quadratic_obligations']=0
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_fake_cpu_speedup(self):
        c=copy.deepcopy(self.full);c['cost_proxy']['claimed_cpu_time_or_speedup']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_candidate_priority_swapped(self):
        c=copy.deepcopy(self.full);c['reported_actions'][0],c['reported_actions'][1]=c['reported_actions'][1],c['reported_actions'][0]
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_advisory_gain_forged(self):
        c=copy.deepcopy(self.full);c['reported_actions'][0]['hypothetical_envelope_gain_exact']='1/8'
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_all_path_claim_from_prefix_rejected(self):
        c=copy.deepcopy(self.partial);c['dictionary_exhausted']=True
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_w15_source_assignment(self):
        c=copy.deepcopy(self.full)
        x=c['source']['w15_original_angle_map_hex']
        c['source']['w15_original_angle_map_hex']='08'+x[2:]
        self.assertFalse(verify(c,self.r16,self.r18).accepted)

    def test_forged_original_w18_receipt(self):
        r=copy.deepcopy(self.r18);r['lean_coq_checked']=True
        self.assertFalse(verify(self.full,self.r16,r).accepted)

    def test_forged_w16_source_receipt(self):
        r=copy.deepcopy(self.r16);r['profiles'].pop()
        self.assertFalse(verify(self.full,r,self.r18).accepted)

    def test_budget_table_not_full_table(self):
        self.assertEqual(len(self.partial['path_atlas']),40)
        self.assertEqual(self.partial['positive_actions_considered'],len(rank_schedule(self.partial['facet_grid_bounds'],self.partial['angle_usage'])))

if __name__=='__main__':unittest.main()
