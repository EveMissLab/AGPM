"""M22 exact field, source parity, receipt tampering, and release test suite."""
from __future__ import annotations
import unittest,copy,json,pathlib,hashlib
from fractions import Fraction as Q
from agpm_m22.producer import status
from agpm_m22.independent_checker import verify
from agpm_m22.field import RealAlgebraicField,choose_prime,irreducible_mod_prime
from agpm_m22 import factors
from agpm_m20 import algebra as a,source as s
from agpm_m21.producer import status as parent_status

ROOT=pathlib.Path(__file__).resolve().parents[1]
REF=json.loads((ROOT/'evidence/M22_REFERENCE_RECEIPTS.json').read_text('utf-8'))
INDEX=json.loads((ROOT/'evidence/M22_CASE_INDEX.json').read_text('utf-8'))
CASES={v['id']:v for v in REF['cases']}

class Core(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(CASES),54)
        self.assertEqual(INDEX['summary']['recovered_legacy_m21_unknown'],4)
        self.assertEqual(INDEX['summary']['new_normalized'],12)
    def test_modp_cubic(self):
        p=(Q(-4),Q(0),Q(0),Q(1));prime=choose_prime(p)
        self.assertTrue(irreducible_mod_prime(p,prime))
        self.assertFalse(irreducible_mod_prime((Q(-1),Q(0),Q(0),Q(1)),prime))
    def test_modp_quartic(self):
        p=(Q(-8),Q(0),Q(0),Q(0),Q(1));prime=choose_prime(p)
        self.assertTrue(irreducible_mod_prime(p,prime))
        self.assertFalse(irreducible_mod_prime((Q(-1),Q(0),Q(0),Q(0),Q(1)),prime))
    def test_modp_bad_prime(self):
        self.assertFalse(irreducible_mod_prime((Q(-2),Q(0),Q(1)),4))
    def test_cubic_field_inverse(self):
        p=(Q(-4),Q(0),Q(0),Q(1));l,r=next((l,r) for l,r in a.isolate(p) if l>0)
        f=RealAlgebraicField(p,(l,r),choose_prime(p))
        x=f.from_x((Q(0),Q(1)));u=f.add(x,f.one)
        self.assertEqual(f.mul(u,f.inv(u)),f.one)
        self.assertEqual(f.mul(f.mul(x,x),x),f.scalar(4))
        self.assertEqual(f.sign(x),1)
    def test_quartic_field_inverse(self):
        p=(Q(-8),Q(0),Q(0),Q(0),Q(1));l,r=next((l,r) for l,r in a.isolate(p) if l>0)
        f=RealAlgebraicField(p,(l,r),choose_prime(p))
        x=f.from_x((Q(0),Q(1)));self.assertEqual(f.mul(f.mul(f.mul(x,x),x),x),f.scalar(8))
        self.assertEqual(f.mul(x,f.inv(x)),f.one)
    def test_reducible_field_rejected(self):
        p=(Q(-1),Q(0),Q(0),Q(1));l,r=next((l,r) for l,r in a.isolate(p) if l>0)
        with self.assertRaises(ValueError):RealAlgebraicField(p,(l,r),7)
    def test_wrong_embedding_rejected(self):
        p=(Q(-4),Q(0),Q(0),Q(1));prime=choose_prime(p)
        with self.assertRaises(ValueError):RealAlgebraicField(p,(Q(-1),Q(1)),prime)
    def test_factor_integer_vs_bool(self):
        src=CASES['GENERIC_REPEATED_VARIABLE_EXISTS']['receipt']
        hints=copy.deepcopy(src['proof']['factor_witness']);hints[0]['factors'][0]['power']=True
        pp,_,_=s.parse(src['source'])
        with self.assertRaises(ValueError):factors.witness(pp,hints)
    def test_algebraic_no_decimal(self):
        r=copy.deepcopy(CASES['UNSUPPORTED_CUBIC_X_CRITICAL']['receipt'])
        idx=next(i for i,z in enumerate(r['proof']['critical_x_roots']) if z['kind']=='algebraic')
        r['proof']['critical_x_roots'][idx]['left']='1.5'
        self.assertFalse(verify(r).accepted)
    def test_source_outside_scope(self):
        rec=copy.deepcopy(CASES['CUBIC_REPEATED_GENERIC_UNKNOWN']['receipt']['source'])
        rec['atoms'][0]['coeffs'].append(['1'])
        self.assertEqual(status(rec)['status'],'REJECTED_SOURCE')
    def test_invalid_bool_source(self):
        rec=copy.deepcopy(CASES['CUBIC_FORALL_FALSE']['receipt']['source'])
        rec['domain']['x']['lower_closed']=0
        self.assertEqual(status(rec)['status'],'REJECTED_SOURCE')


def _fixture_case(name):
    rec=CASES[name]['receipt']
    src=rec['source']
    if CASES[name]['group']=='legacy':ans=status(src)
    else:
        raw=json.loads((ROOT/'fixtures/m22_new'/(name+'.json')).read_text('utf-8'))
        ans=status(src,raw['factor_hints'],prefer_new=True)
    return ans


def _make_produce_test(name):
    def test(self):
        ans=_fixture_case(name)
        self.assertEqual(ans['status'],'CERTIFIED',name)
        self.assertEqual(a.canonical(ans['receipt']),a.canonical(CASES[name]['receipt']))
    return test


def _make_check_test(name):
    def test(self):
        v=verify(CASES[name]['receipt'])
        self.assertTrue(v.accepted,name+' '+v.detail)
    return test

class Sources(unittest.TestCase):pass
class Receipts(unittest.TestCase):pass
for source_name in CASES:
    setattr(Sources,'test_build_'+source_name,_make_produce_test(source_name))
    setattr(Receipts,'test_check_'+source_name,_make_check_test(source_name))

class Tamper(unittest.TestCase):
    def setUp(self):
        self.normalized=CASES['UNSUPPORTED_CUBIC_X_CRITICAL']['receipt']
        self.factor=CASES['GENERIC_SHARED_Y2_X_EXISTS']['receipt']
        self.base=CASES['QUARTIC_ALGEBRAIC_BASE_EXISTS']['receipt']
    def reject(self,rec):
        self.assertFalse(verify(rec).accepted)
    def test_forged_truth(self):
        z=copy.deepcopy(self.normalized);z['result']['truth']=not z['result']['truth'];self.reject(z)
    def test_forged_hash(self):
        z=copy.deepcopy(self.normalized);z['source_sha256']='0'*64;self.reject(z)
    def test_forged_scope(self):
        z=copy.deepcopy(self.normalized);z['scope_guards']['general_cad']=True;self.reject(z)
    def test_forged_boolean_truth_as_int(self):
        z=copy.deepcopy(self.normalized);z['result']['truth']=1;self.reject(z)
    def test_wrong_factor(self):
        z=copy.deepcopy(self.factor);z['proof']['factor_witness'][0]['factors'][0]['coeffs'][0]=['1','-1'];self.reject(z)
    def test_factor_multiplicity(self):
        z=copy.deepcopy(CASES['GENERIC_REPEATED_VARIABLE_EXISTS']['receipt']);z['proof']['factor_witness'][0]['factors'][0]['power']=3;self.reject(z)
    def test_omitted_x_root(self):
        z=copy.deepcopy(self.normalized);z['proof']['critical_x_roots'].pop();self.reject(z)
    def test_omitted_y_root(self):
        z=copy.deepcopy(self.base);root=next(r for r in z['proof']['x_cells'] if r['kind']=='algebraic_critical_x');root['fiber_root_intervals'].pop();self.reject(z)
    def test_wrong_irred_prime(self):
        z=copy.deepcopy(self.base);r=next(r for r in z['proof']['critical_x_roots'] if r['kind']=='algebraic');r['mod_irred_prime']=4;self.reject(z)
    def test_wrong_minimal_polynomial(self):
        z=copy.deepcopy(self.base);r=next(r for r in z['proof']['critical_x_roots'] if r['kind']=='algebraic');r['minpoly']=['-1','0','0','0','1'];self.reject(z)
    def test_false_cell_sign(self):
        z=copy.deepcopy(self.factor);z['proof']['x_cells'][0]['cells'][0]['atom_signs'][0]=0;self.reject(z)
    def test_flip_boundary_flag(self):
        z=copy.deepcopy(self.normalized);z['source']['domain']['y']['upper_closed']=True;self.reject(z)
    def test_swap_ledger(self):
        z=copy.deepcopy(self.factor);z['proof']['subresultant_chain']=[];self.reject(z)
    def test_altered_factor_set(self):
        z=copy.deepcopy(self.factor);z['proof']['reduced_factors'].pop();self.reject(z)
    def test_forged_parent_result(self):
        z=copy.deepcopy(CASES['CUBIC_INTERSECT_Y_ONE']['receipt']);z['proof']['m21_receipt']['result']['truth']=False;self.reject(z)
    def test_bad_rational_root(self):
        z=copy.deepcopy(CASES['QUARTIC_SHARED_GENERIC_UNKNOWN']['receipt']);r=next(k for k in z['proof']['critical_x_roots'] if k['kind']=='rational');r['value']='1/3';self.reject(z)
    def test_wrong_cell_quantifier(self):
        z=copy.deepcopy(self.normalized);z['result']['quantifier']='FORALL';self.reject(z)
    def test_wrong_equality_sign(self):
        z=copy.deepcopy(self.factor);z['proof']['factor_witness'][0]['factors'][0]['power']=0;self.reject(z)
    def test_mismatched_parent_source(self):
        z=copy.deepcopy(CASES['CUBIC_INTERSECT_Y_ONE']['receipt']);z['proof']['m21_receipt']['source']['source_id']='FORGED';self.reject(z)
    def test_proof_schema_forged(self):
        z=copy.deepcopy(self.normalized);z['schema']='universal-CAD';self.reject(z)

if __name__=='__main__':unittest.main()
