"""W20 independent receipt verification, source tamper rejection, and scope guards."""
from __future__ import annotations
import copy,json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w20_checker import verify,digest,P19,P16,P19_MAIN

class W20Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w19=json.loads((ROOT/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.w16=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.replay=json.loads((ROOT/'evidence/AGPM_MOSER_W20_REFERENCE_REPLAY.json').read_text('utf8'))
        cls.good=[p['certificate'] for p in cls.replay['profiles']]
    def rejects(self,f):
        trial=copy.deepcopy(self.good[0]);f(trial)
        out=verify(trial,self.w19,self.w16)
        self.assertFalse(out.accepted,out)
    def test_full_accepted(self):self.assertTrue(verify(self.good[0],self.w19,self.w16).accepted)
    def test_budget_accepted(self):self.assertTrue(verify(self.good[1],self.w19,self.w16).accepted)
    def test_original_receipts_pinned(self):
        self.assertEqual(digest(self.w19),P19)
        self.assertEqual(digest(self.w16),P16)
        self.assertEqual(digest(self.w19['profiles'][0]['certificate']),P19_MAIN)
    def test_strict_budget_not_universal(self):
        self.assertFalse(self.good[1]['exhausted_all_retained_paths'])
        self.assertEqual(self.good[1]['source_paths_examined'],40)
    def test_strict_full_is_complete_retained(self):
        self.assertTrue(self.good[0]['exhausted_all_retained_paths'])
        self.assertEqual(self.good[0]['source_paths_examined'],677)
    def test_critical_four_facet_release(self):
        self.assertEqual([f['facet_index'] for f in self.good[0]['facet_releases'] if F(f['released_support_exact'])>0], [0,2,4,6])
    def test_shortcase_no_new_optimum(self):
        self.assertFalse(self.replay['new_moser_optimum_proved'])
    def test_all_se2_positive_slack(self):
        self.assertTrue(all(F(r['min_support_slack_exact'])>0 for r in self.good[0]['rerouted_paths']))

# Every injected falsehood must fail independently; mutation cannot be repaired
# by merely updating a source digest.
mutations={
 'forged_area':lambda c:c.update(new_area_exact='1/16'),
 'wrong_new_polygon':lambda c:c['new_polygon'][0].__setitem__(0,'0'),
 'fake_parent_main':lambda c:c.update(parent_w19_main_sha256='0'*64),
 'fake_parent_receipt':lambda c:c.update(parent_w19_replay_sha256='f'*64),
 'fake_w15':lambda c:c.update(parent_w15_replay_sha256='f'*64),
 'switched_fraction':lambda c:c['facet_releases'][0].update(released_support_exact='1/16'),
 'switched_normal':lambda c:c['facet_releases'][0].update(common_upper_exact='1'),
 'dropped_reroute':lambda c:c['rerouted_paths'].pop(),
 'duplicated_reroute':lambda c:c['rerouted_paths'][1].update(path_index=c['rerouted_paths'][0]['path_index']),
 'wrong_motion_angle':lambda c:c['rerouted_paths'][0].update(new_cayley_t_exact='1'),
 'wrong_motion_translation':lambda c:c['rerouted_paths'][0].update(translation_exact=['5','5']),
 'wrong_motion_slack':lambda c:c['rerouted_paths'][0].update(min_support_slack_exact='1'),
 'faked_original_cell':lambda c:c['rerouted_paths'][0].update(old_cell=8),
 'uncertified_area':lambda c:c.update(area_reduction_exact='1'),
 'unproven_scope':lambda c:c['scope_guards'].update(unconditional_world_moser_optimum_proved=True),
 'machine_checked_forgery':lambda c:c['scope_guards'].update(lean_coq_checked=True),
 'fake_runtime_speed':lambda c:c['cost_proxy'].update(cpu_time_claimed=True),
 'wrong_inherited_hash':lambda c:c.update(inherited_ids_sha256='ab'*32),
 'wrong_inherited_count':lambda c:c.update(inherited_path_count=664),
 'wrong_source_prefix':lambda c:c['source'].update(source_prefix=40),
 'fake_quota':lambda c:c.update(source_paths_examined=1089),
 'false_exhaustion':lambda c:c.update(exhausted_all_retained_paths=False),
 'added_fake_field':lambda c:c.update(unknown_field=1),
 'changed_cost':lambda c:c['cost_proxy'].update(inherited_facet_comparisons=0),
 'switched_action':lambda c:c.update(certified_new_action_facets=[0,1,2,3]),
 'fake_origin_source':lambda c:c['source'].update(parent_w19_commit='1234567'),
 'fake_dictionary':lambda c:c.update(source_dictionary_paths=677)
}
for key,f in mutations.items():
    def verify_tamper(self,fun=f):self.rejects(fun)
    setattr(W20Integration,'test_reject_'+key,verify_tamper)

if __name__=='__main__':unittest.main()
