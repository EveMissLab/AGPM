"""AGPM-M1 real-integration and mutation tests, run on the user's W0 worktree."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import unittest
from eml_t2a.agpm.moser_w0_core import digest
try:
    from eml_t2a.agpm.moser_w1_prover import issue
    from eml_t2a.agpm.moser_w1_checker import verify
    MISSING=None
except ImportError as exc:
    MISSING=str(exc)
SAMPLE=Path(__file__).resolve().parents[1]/'examples/agpm_moser_w1_affine_families.json'

@unittest.skipIf(MISSING is not None,'upstream AGPM-M1 not installed here: '+str(MISSING))
class TestW1Integration(unittest.TestCase):
    def setUp(self):
        self.s=json.loads(SAMPLE.read_text(encoding='utf-8'))
        self.receipt=issue(self.s)
    def mutate(self,operation):
        obj=copy.deepcopy(self.receipt)
        operation(obj)
        self.assertFalse(verify(obj).accepted)
    def test_quantified_certificate_scope(self):
        verdict=verify(self.receipt)
        self.assertTrue(verdict.accepted,verdict.detail)
        self.assertEqual(verdict.verdict,'ACCEPTED_CONTINUUM_AFFINE_FAMILIES')
        self.assertEqual((self.receipt['family_count'],self.receipt['cell_count'],self.receipt['endpoint_witness_count']),(3,4,28))
        self.assertFalse(self.receipt['global_moser_proved'])
    def test_replay_stable(self):self.assertEqual(issue(self.s),self.receipt)
    def test_reject_global_moser_claim(self):self.mutate(lambda o:o.__setitem__('global_moser_proved',True))
    def test_reject_all_curves_claim(self):self.mutate(lambda o:o.__setitem__('covers_all_unit_length_curves',True))
    def test_reject_external_bound_claim(self):self.mutate(lambda o:o.__setitem__('external_bound_improved',True))
    def test_reject_formal_lean_claim(self):self.mutate(lambda o:o.__setitem__('lean_machine_checked',True))
    def test_reject_false_quantifier(self):self.mutate(lambda o:o.__setitem__('forall_parameters_in_declared_families',False))
    def test_reject_false_motion_quantifier(self):self.mutate(lambda o:o.__setitem__('exists_isometry_per_parameter',False))
    def test_reject_forged_area(self):self.mutate(lambda o:o.__setitem__('polygon_area_exact','1/2'))
    def test_reject_source_hash(self):self.mutate(lambda o:o.__setitem__('source_sha256','0'*64))
    def test_reject_missing_cell(self):self.mutate(lambda o:o['families'][0]['cells'].pop())
    def test_reject_forged_left_endpoint(self):self.mutate(lambda o:o['families'][0]['cells'][0]['endpoints'][0].__setitem__('parameter','1/4'))
    def test_reject_forged_vertex(self):self.mutate(lambda o:o['families'][0]['cells'][0]['endpoints'][0]['transformed_vertices'][0].__setitem__(0,'1/2'))
    def test_reject_forged_m1_witness(self):self.mutate(lambda o:o['families'][0]['cells'][0]['endpoints'][0]['m1_vertex_receipts'][0].__setitem__('witness',['1/2','1/2']))
    def test_reject_missing_second_endpoint_proof(self):self.mutate(lambda o:o['families'][0]['cells'][0]['endpoints'].pop())
    def test_reject_forged_m1_formula(self):self.mutate(lambda o:o['families'][0]['cells'][0]['endpoints'][0]['m1_vertex_receipts'][0].__setitem__('formula',{'tag':'band','axis':0,'lower':'0','upper':'1'}))
    def test_reject_mutated_length_even_with_hash_updated(self):
        def op(o):
            o['source']['families'][0]['links'][0]['length_affine'][1]='1/7'
            o['source_sha256']=digest(o['source'])
        self.mutate(op)
    def test_reject_mutated_motion_even_with_hash_updated(self):
        def op(o):
            o['source']['families'][2]['placement_cells'][0]['motion']['cos']='1'
            o['source_sha256']=digest(o['source'])
        self.mutate(op)
    def test_reject_reordered_families(self):self.mutate(lambda o:o['families'].reverse())
    def test_reject_changed_bridge_label(self):self.mutate(lambda o:o.__setitem__('bridge','SAMPLE_ONLY'))
    def test_reject_changed_claim(self):self.mutate(lambda o:o.__setitem__('claim','MOSER_THEOREM_PROVED'))
    def test_reject_boolean_count(self):self.mutate(lambda o:o.__setitem__('endpoint_witness_count',True))

if __name__=='__main__':unittest.main()
