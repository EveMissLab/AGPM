from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

DELTA=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(DELTA/'src'))
from agpm_m14.independent_checker import check,parse,GUARDS,MODES
from agpm_m14.producer import fingerprint,make
from fractions import Fraction as Q

FILES=sorted((DELTA/'fixtures').glob('*.json'))


def load(path):return json.loads(path.read_text('utf-8'))


def assert_bad(tc,obj,which):
    s=copy.deepcopy(obj['source']);r=copy.deepcopy(obj['receipt'])
    which(s,r)
    tc.assertFalse(check(s,r).accepted, msg=str(which))


def tc_factory(path,kind):
    def test(self):
        obj=load(path)
        if kind=='accept':
            d=check(obj['source'],obj['receipt']);self.assertTrue(d.accepted,d.reason)
            self.assertEqual(d.verdict,'PASS_IN_DECLARED_REAL_SEMIALGEBRAIC_SCOPE')
        elif kind=='source_no_rehash':
            assert_bad(self,obj,lambda s,r:s.__setitem__('source_id',s['source_id']+'Z'))
        elif kind=='false_as_zero':
            assert_bad(self,obj,lambda s,r:r['scope_guards'].__setitem__('rh_proved',0))
        elif kind=='false_as_none':
            assert_bad(self,obj,lambda s,r:r['scope_guards'].__setitem__('grh_proved',None))
        elif kind=='false_as_string':
            assert_bad(self,obj,lambda s,r:r['scope_guards'].__setitem__('lean_coq_checked','false'))
        elif kind=='fake_claim':
            assert_bad(self,obj,lambda s,r:r.__setitem__('claim','RH_PROVED'))
        elif kind=='extra_field':
            assert_bad(self,obj,lambda s,r:r.__setitem__('hallucination',True))
        elif kind=='bad_schema':
            assert_bad(self,obj,lambda s,r:r.__setitem__('schema','agpm-m13-geometry-proof-gateway-v1'))
        elif kind=='fake_scope':
            def f(s,r):
                s['scope']='ALL_COMPLEX_NUMBERS';r['source_sha256']=fingerprint(s)
            assert_bad(self,obj,f)
        elif kind=='hidden_source_theory':
            def f(s,r):
                s['theory']='ALL_SEMIALGEBRAIC_PREDICATES';r['source_sha256']=fingerprint(s)
            assert_bad(self,obj,f)
        elif kind=='proof_extra':
            assert_bad(self,obj,lambda s,r:r['proof'].__setitem__('skip_math',True))
        elif kind=='bad_projection':
            def f(s,r):
                s['projection'].append([]);r['source_sha256']=fingerprint(s)
            assert_bad(self,obj,f)
        elif kind=='unrecognized_mode':
            assert_bad(self,obj,lambda s,r:r.__setitem__('mode','GENERAL_THEOREM'))
        elif kind=='source_bool_dimension':
            def f(s,r):
                s['dimension']=True;r['source_sha256']=fingerprint(s)
            assert_bad(self,obj,f)
        elif kind=='point_fake_or_sos_wrong':
            def f(s,r):
                if 'source_point' in r['proof']:
                    r['proof']['source_point']=['1000']*s['dimension']
                elif 'derivations' in r['proof']:
                    r['proof']['derivations'][0][0]['squares'][0]['weight']='2'
                else:
                    r['proof']['terms'][0]['squares'][0]['weight']='2'
            assert_bad(self,obj,f)
        else:raise AssertionError(kind)
    return test

class M14SourceAndArithmetic(unittest.TestCase):
    def test_fixture_count(self):self.assertEqual(len(FILES),12)
    def test_no_checker_dependency_on_producer(self):
        p=(DELTA/'src'/'agpm_m14'/'independent_checker.py').read_text()
        self.assertNotIn('from . import producer',p)
        self.assertNotIn('from agpm_m14.producer',p)
        self.assertNotIn('from . import arith',p)
    def test_declared_scope_false(self):
        self.assertFalse(any(GUARDS.values()))
        self.assertEqual(len(MODES),4)
    def test_expected_math_semantics(self):
        s=load(DELTA/'fixtures'/'nonlinear_disk_inclusion.json')['source']
        n,g,im,tgt,pull=parse(s)
        self.assertEqual(n,2)
        self.assertEqual(g[0],pull[0])
    def test_disjoint_identity_not_vacuous_source(self):
        s=load(DELTA/'fixtures'/'quadratic_disjoint.json')['source']
        self.assertEqual(s['source_constraints'][0][0]['coeff'],'-1')
    def test_inclusion_and_counterexample_separate_goals(self):
        a=load(DELTA/'fixtures'/'nonlinear_witness.json')
        b=load(DELTA/'fixtures'/'inclusion_counterexample.json')
        self.assertEqual(a['source'],b['source'])
        self.assertNotEqual(a['receipt']['mode'],b['receipt']['mode'])
    def test_rehash_not_proof(self):
        a=load(DELTA/'fixtures'/'unbounded_cubic.json')
        a['source']['projection']=[[{'exp':[0],'coeff':'1'}]]
        a['receipt']['source_sha256']=fingerprint(a['source'])
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_negative_fraction_not_sos_weight(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['proof']['derivations'][0][0]['squares'][0]['weight']='-1'
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_float_term_not_canonical(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['proof']['derivations'][0][0]['squares'][0]['poly'][0]['coeff']='1.0'
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_duplicate_exponents_rejected(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        sq=a['receipt']['proof']['derivations'][0][0]['squares'][0]
        sq['poly'].append(copy.deepcopy(sq['poly'][0]))
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_boolean_exponent_rejected(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['source']['projection'][0][0]['exp'][0]=True
        a['receipt']['source_sha256']=fingerprint(a['source'])
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_wrong_source_in_witness(self):
        a=load(DELTA/'fixtures'/'nonlinear_witness.json')
        a['receipt']['proof']['source_point']=['2']
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_no_target_violation_in_counterexample(self):
        a=load(DELTA/'fixtures'/'inclusion_counterexample.json')
        a['receipt']['proof']['source_point']=['1/2']
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_noninjective_projection_not_witness_lift(self):
        a=load(DELTA/'fixtures'/'nonlinear_witness.json')
        # x=-1/2 has same x^2 image but if source restricted to x>=0 it is not a source witness.
        s=a['source'];s['source_constraints'].append([{'exp':[1],'coeff':'1'}])
        a['receipt']['source_sha256']=fingerprint(s)
        a['receipt']['proof']['source_point']=['-1/2']
        self.assertFalse(check(s,a['receipt']).accepted)
    def test_truncated_sos_identity_fails(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['proof']['derivations'][0][0]['squares'].pop()
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_wrong_target_after_rehash_fails(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['source']['target_constraints'][0]=[{'exp':[0],'coeff':'-1'}]
        a['receipt']['source_sha256']=fingerprint(a['source'])
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_duplicate_preordering_subset_rejected(self):
        a=load(DELTA/'fixtures'/'quadratic_disjoint.json')
        a['receipt']['proof']['terms'].append(copy.deepcopy(a['receipt']['proof']['terms'][0]))
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_negative_disjoint_multiplier(self):
        a=load(DELTA/'fixtures'/'quadratic_disjoint.json')
        a['receipt']['proof']['terms'][0]['squares'][0]['weight']='-2'
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_omitted_disjoint_term_rejected(self):
        a=load(DELTA/'fixtures'/'quadratic_disjoint.json')
        a['receipt']['proof']['terms'].pop()
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_false_leakage_declaration_rejected(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['scope_guards']['complete_quantifier_elimination']=True
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_strict_poly_coefficient_fraction(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['proof']['derivations'][0][0]['squares'][0]['poly'][0]['coeff']='2/2'
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_zero_square_rejected(self):
        a=load(DELTA/'fixtures'/'global_sos_squares.json')
        a['receipt']['proof']['derivations'][0][0]['squares'][0]['poly']=[]
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_cannot_trade_witness_for_inclusion(self):
        a=load(DELTA/'fixtures'/'nonlinear_witness.json')
        a['receipt']['mode']='GLOBAL_INCLUDED';a['receipt']['claim']=MODES['GLOBAL_INCLUDED']
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_cannot_treat_unbounded_real_as_integer_set(self):
        a=load(DELTA/'fixtures'/'unbounded_cubic.json')
        a['source']['theory']='INTEGER_POLYNOMIAL_ONLY';a['receipt']['source_sha256']=fingerprint(a['source'])
        self.assertFalse(check(a['source'],a['receipt']).accepted)
    def test_falsely_asserted_strict_bound(self):
        a=load(DELTA/'fixtures'/'quadratic_disjoint.json')
        a['source']['strict']=True;a['receipt']['source_sha256']=fingerprint(a['source'])
        self.assertFalse(check(a['source'],a['receipt']).accepted)

KINDS=(
    'accept','source_no_rehash','false_as_zero','false_as_none','false_as_string',
    'fake_claim','extra_field','bad_schema','fake_scope','hidden_source_theory',
    'proof_extra','bad_projection','unrecognized_mode','source_bool_dimension',
    'point_fake_or_sos_wrong'
)
for path in FILES:
    for kind in KINDS:
        setattr(M14SourceAndArithmetic,'test_fixture_'+path.stem+'_'+kind,tc_factory(path,kind))

if __name__=='__main__':unittest.main()
