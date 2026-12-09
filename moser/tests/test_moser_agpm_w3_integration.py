import copy,json,unittest
from pathlib import Path
from eml_t2a.agpm import moser_w3_prover as prover
from eml_t2a.agpm import moser_w3_checker as checker

ROOT=Path(__file__).resolve().parents[1]
SOURCES=json.loads((ROOT/'examples/agpm_moser_w3_finite_dictionaries.json').read_text(encoding='utf-8'))['cases']

class TestW3Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.certs=[prover.issue(s) for s in SOURCES]
        for c in cls.certs:
            v=checker.verify(c)
            if not v.accepted:raise AssertionError(v)

    def broken(self,idx,modifier):
        c=copy.deepcopy(self.certs[idx]);modifier(c)
        v=checker.verify(c)
        self.assertFalse(v.accepted,v)

    def test_complete_accepted(self):self.assertTrue(checker.verify(self.certs[0]).accepted)
    def test_partial_accepted(self):self.assertTrue(checker.verify(self.certs[1]).accepted)
    def test_narrow_accepted(self):self.assertTrue(checker.verify(self.certs[2]).accepted)
    def test_complete_grid_count(self):self.assertEqual(self.certs[0]['dictionary']['total_paths'],1089)
    def test_complete_processed_count(self):self.assertEqual(self.certs[0]['dictionary']['processed_paths'],1089)
    def test_partial_processed_count(self):self.assertEqual(self.certs[1]['dictionary']['processed_paths'],40)
    def test_full_has_all_margins(self):self.assertEqual(self.certs[0]['insufficient_margin_count'],0)
    def test_full_has_81_exact_witnesses(self):self.assertEqual(self.certs[0]['accepted_m1_count'],81)
    def test_partial_must_not_claim_global(self):self.assertFalse(self.certs[1]['all_curve_parameters_covered'])
    def test_narrow_must_not_claim_global(self):self.assertFalse(self.certs[2]['all_curve_parameters_covered'])
    def test_identity_is_se2(self):self.assertTrue(all(c['all_placements_in_SE2'] for c in self.certs))
    def test_full_outcome(self):self.assertEqual(self.certs[0]['outcome'],'COARSE_NORMALIZED_CLASS_COVER_CERTIFIED')
    def test_partial_outcome(self):self.assertEqual(self.certs[1]['outcome'],'NOT_EXHAUSTED')
    def test_narrow_outcome(self):self.assertEqual(self.certs[2]['outcome'],'INSUFFICIENT_IDENTITY_PLACEMENT')
    def test_replay_exact(self):self.assertEqual(prover.issue(SOURCES[0]),self.certs[0])
    def test_m1_witness_spoof(self):self.broken(0,lambda c:c['accepted_vertices'][0]['m1_witness'].update(witness=['9','9']))
    def test_m1_formula_spoof(self):self.broken(0,lambda c:c['accepted_vertices'][0]['m1_witness'].update(formula={'tag':'not','child':c['accepted_vertices'][0]['m1_witness']['formula']}))
    def test_m1_box_spoof(self):self.broken(0,lambda c:c['accepted_vertices'][0]['m1_witness'].update(box=[['0','1'],['0','1']]))
    def test_remove_m1_point(self):self.broken(0,lambda c:c['accepted_vertices'].pop())
    def test_fake_margin(self):self.broken(0,lambda c:c['accepted_vertices'][0].update(linf_clearance='10'))
    def test_fake_net_size(self):self.broken(0,lambda c:c['dictionary'].update(total_paths=1088))
    def test_fake_net_digest(self):self.broken(0,lambda c:c['dictionary'].update(all_paths_sha256='0'*64))
    def test_fake_prefix_digest(self):self.broken(1,lambda c:c['dictionary'].update(processed_prefix_sha256='0'*64))
    def test_fake_unique_count(self):self.broken(0,lambda c:c['dictionary'].update(unique_processed_vertices=80))
    def test_untrue_exhausted(self):self.broken(1,lambda c:c['dictionary'].update(exhausted=True))
    def test_untrue_global(self):self.broken(1,lambda c:c.update(all_curve_parameters_covered=True))
    def test_untrue_narrow_global(self):self.broken(2,lambda c:c.update(all_curve_parameters_covered=True))
    def test_bad_prefix_budget_source(self):self.broken(0,lambda c:c['source'].update(path_budget=40))
    def test_wrong_source_sha(self):self.broken(0,lambda c:c.update(source_sha256='f'*64))
    def test_wrong_area(self):self.broken(0,lambda c:c.update(container_area_exact='8'))
    def test_wrong_epsilon(self):self.broken(0,lambda c:c['dictionary'].update(epsilon='1/16'))
    def test_wrong_q(self):self.broken(0,lambda c:c['dictionary'].update(grid_step='1/2'))
    def test_wrong_n(self):self.broken(0,lambda c:c['dictionary'].update(mesh_intervals=3))
    def test_counterexample_forgery(self):self.broken(2,lambda c:c.update(counterexample_to_moser=True))
    def test_optimized_forgery(self):self.broken(0,lambda c:c.update(geometry_optimality_proved=True))
    def test_competitive_forgery(self):self.broken(0,lambda c:c.update(competitive_moser_upper_bound_proved=True))
    def test_formal_kernel_forgery(self):self.broken(0,lambda c:c.update(machine_formally_proved=True))
    def test_e2_forgery(self):self.broken(0,lambda c:c.update(reflection_used=True))
    def test_se2_forgery(self):self.broken(0,lambda c:c.update(all_placements_in_SE2=False))
    def test_not_all_unit_paths_are_exactly_one(self):
        self.assertTrue(self.certs[0]['dictionary']['overapproximation_not_all_length_one_paths'])
    def test_overapprox_forgery(self):self.broken(0,lambda c:c['dictionary'].update(overapproximation_not_all_length_one_paths=False))
    def test_remove_negative_entry(self):self.broken(2,lambda c:c['insufficient_margin_vertices'].pop())
    def test_zero_negative_count_forgery(self):self.broken(2,lambda c:c.update(insufficient_margin_count=0))
    def test_note_removed(self):self.broken(0,lambda c:c.update(note='Moser conjecture solved'))
    def test_wrong_claim(self):self.broken(0,lambda c:c.update(outcome='COARSE_MOSER_OPTIMUM_PROVED'))
    def test_scope_forgery(self):self.broken(0,lambda c:c.update(scope='ALL_MOSER_OPTIMIZERS_PROVED'))

if __name__=='__main__':unittest.main()
