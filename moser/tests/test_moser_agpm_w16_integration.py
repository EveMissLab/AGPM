"""W16 independent-checker acceptance/rejection and tamper scenarios."""
from pathlib import Path
import sys,unittest,copy,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_checker import verify,digest
from eml_t2a.agpm.moser_w16_prover import issue

class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.full=data['profiles'][0]['certificate'];cls.partial=data['profiles'][1]['certificate']

    def test_full_accept(self):self.assertTrue(verify(self.full).accepted)
    def test_partial_accept(self):self.assertTrue(verify(self.partial).accepted)
    def test_full_outcome(self):self.assertEqual(self.full['outcome'],'CERTIFIED_CLOSED_QUANTIZATION_SOURCE_CLASSIFICATION')
    def test_partial_nonexhaustive(self):self.assertFalse(self.partial['source_classification_complete'])
    def test_full_677(self):self.assertEqual(len(self.full['witnesses']),677)
    def test_partial_40(self):self.assertEqual(len(self.partial['witnesses']),40)
    def test_full_boundary_160(self):self.assertEqual(self.full['closed_square_boundary_witness_count'],160)
    def test_source_replay(self):self.assertEqual(digest(self.full['source']),self.full['source_sha256'])
    def test_producer_recreates_full(self):self.assertEqual(issue(self.full['source']),self.full)
    def test_producer_recreates_partial(self):self.assertEqual(issue(self.partial['source']),self.partial)
    def test_receipt_guard_false(self):self.assertFalse(self.full['scope_guards']['moser_optimum_proved'])

# Every attack must be rejected by the producer-independent exact-rational checker.
def patcher(name,change):
    def t(self):
        cert=copy.deepcopy(self.full)
        change(cert)
        self.assertFalse(verify(cert).accepted,name)
    setattr(Integration,'test_reject_'+name,t)

patcher('missing_row',lambda c:c['witnesses'].pop(1))
patcher('extra_row',lambda c:c['witnesses'].append(copy.deepcopy(c['witnesses'][-1])))
patcher('reverse_rows',lambda c:c['witnesses'].reverse())
patcher('wrong_path_index',lambda c:c['witnesses'][0].__setitem__('path_index',999))
patcher('wrong_first_distance',lambda c:c['witnesses'][0].__setitem__('first_squared_distance','0'))
patcher('wrong_second_distance',lambda c:c['witnesses'][1].__setitem__('second_squared_distance','0'))
patcher('half_coordinate_float',lambda c:c['witnesses'][1]['sample_at_half'].__setitem__(0,'0.0'))
patcher('one_coordinate_float',lambda c:c['witnesses'][1]['sample_at_one'].__setitem__(0,'0.0'))
patcher('outside_cell',lambda c:c['witnesses'][0]['sample_at_half'].__setitem__(0,'100'))
patcher('too_long',lambda c:c['witnesses'][0]['sample_at_one'].__setitem__(0,'99/128'))
patcher('denominator_grid',lambda c:c['witnesses'][2]['sample_at_half'].__setitem__(1,'1/129'))
patcher('bad_boundary_flag',lambda c:c['witnesses'][0].__setitem__('closed_square_boundary_used',not c['witnesses'][0]['closed_square_boundary_used']))
patcher('boundary_false_count',lambda c:c.__setitem__('closed_square_boundary_witness_count',0))
patcher('wrong_dual_list',lambda c:c['w15_dual_excluded_indices'].pop())
patcher('wrong_pair_list',lambda c:c['w14_pairwise_excluded_indices'].pop())
patcher('wrong_retained_list',lambda c:c['retained_indices'].pop())
patcher('stale_parent_sha',lambda c:c.__setitem__('parent_w15_replay_sha256','0'*64))
patcher('stale_parent_commit',lambda c:c.__setitem__('parent_w15_commit','0'*40))
patcher('forged_source_sha',lambda c:c.__setitem__('source_sha256','0'*64))
patcher('forged_source_grid',lambda c:c['source'].__setitem__('rational_lift_grid','1/256'))
patcher('forged_source_semantics',lambda c:c['source'].__setitem__('source_semantics','DETERMINISTIC_TIES_TO_EVEN'))
patcher('forged_complete_false',lambda c:c.__setitem__('source_classification_complete',False))
patcher('forged_count',lambda c:c.__setitem__('closed_liftable_total',676))
patcher('forged_area_improvement',lambda c:c.__setitem__('new_area_improvement_exact','1/100'))
patcher('forged_new_bound',lambda c:c['scope_guards'].__setitem__('new_moser_area_bound',True))
patcher('forged_moser_proof',lambda c:c['scope_guards'].__setitem__('moser_optimum_proved',True))
patcher('forged_native_cad',lambda c:c['scope_guards'].__setitem__('m15_m22_native_executed',True))
patcher('forged_parent_replay',lambda c:c['scope_guards'].__setitem__('w15_parent_replayed_by_receipt_itself',True))
patcher('forged_tie_proof',lambda c:c['scope_guards'].__setitem__('deterministic_tie_break_certified',True))
patcher('forged_lean',lambda c:c['scope_guards'].__setitem__('lean_machine_checked',True))
patcher('unexpected_field',lambda c:c.__setitem__('new_claim','proved'))
patcher('forged_note',lambda c:c.__setitem__('note','Moser optimum proven'))

if __name__=='__main__':unittest.main()
