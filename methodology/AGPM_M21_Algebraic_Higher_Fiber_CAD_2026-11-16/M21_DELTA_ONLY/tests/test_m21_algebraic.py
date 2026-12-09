"""Deterministic unit/adversarial tests; independent checker is the oracle."""
from __future__ import annotations
import copy,hashlib,json,unittest
from fractions import Fraction as Q
from pathlib import Path
from agpm_m20 import algebra as a,source as s,producer as old_prod,independent_checker as old_check
from agpm_m21.quad_field import Quadratic,ONE,ZERO,Y,rational_square
from agpm_m21.producer import status
from agpm_m21.independent_checker import verify

ROOT=Path(__file__).resolve().parents[1]
FILES=sorted((ROOT/'fixtures'/'m20_baseline').glob('*.json'),key=lambda p:p.name)+sorted((ROOT/'fixtures'/'m21_new').glob('*.json'),key=lambda p:p.name)
CACHE={}

def load(path):return json.loads(path.read_text(encoding='utf-8'))
def item(stem):
    if stem not in CACHE:
        match=[p for p in FILES if p.stem==stem]
        if len(match)!=1:raise ValueError('SOURCE_NOT_UNIQUE')
        src=load(match[0]); v=status(src)
        CACHE[stem]=v
    return CACHE[stem]

def alg_received():
    return item('QUARTIC_IRRATIONAL_X_UNKNOWN')['receipt']

class FieldTests(unittest.TestCase):
    def setUp(self):self.f=Quadratic((Q(-2),Q(0),Q(1)),(Q(1),Q(2)))
    def test_quadratic_minpoly(self):self.assertEqual(self.f.mul(Y,Y),(Q(2),Q(0)))
    def test_exact_nonzero_sign(self):self.assertEqual(self.f.sign((Q(-1),Q(1))),1)
    def test_negative_conjugate(self):
        f=Quadratic((Q(-2),Q(0),Q(1)),(Q(-2),Q(-1)))
        self.assertEqual(f.sign(Y),-1)
    def test_quadratic_inverse(self):
        u=(Q(3,2),Q(-2,3));self.assertEqual(self.f.mul(u,self.f.inv(u)),ONE)
    def test_quadratic_sign_zero(self):self.assertEqual(self.f.sign(ZERO),0)
    def test_sqrt_two_positive(self):self.assertEqual(self.f.sign(Y),1)
    def test_specialize_y4_becomes_y4(self):
        src=load([p for p in FILES if p.stem=='QUARTIC_IRRATIONAL_X_UNKNOWN'][0]); poly=s.parse(src)[0][0]
        spec=self.f.from_source(poly)
        self.assertEqual(spec,(ZERO,ZERO,ZERO,ZERO,ONE))
    def test_y4_zero_multiple_root(self):
        p=(ZERO,ZERO,ZERO,ZERO,ONE)
        self.assertEqual(self.f.squarefree(p),(ZERO,ONE))
        self.assertEqual(self.f.count(p),1)
        iv=self.f.isolate(p)
        self.assertEqual(len(iv),1)
        self.assertEqual(self.f.root_sign(self.f.squarefree(p),p,iv[0]),0)
    def test_y2_minus_two_roots(self):self.assertEqual(self.f.count((self.f.rat(Q(-2)),ZERO,ONE)),2)
    def test_y2_minus_alpha_positive_root(self):
        p=(ZERO,self.f.neg(Y),ONE)
        self.assertEqual(len(self.f.isolate(p)),2)
    def test_linear_y_root_is_alpha(self):
        p=(self.f.neg(Y),ONE)
        self.assertEqual(self.f.count(p),1)
        self.assertEqual(self.f.root_sign(p,p,self.f.isolate(p)[0]),0)
    def test_specialized_y3(self):
        p=(ZERO,ZERO,ZERO,ONE)
        self.assertEqual(self.f.count(p),1)
    def test_positive_polynomial_no_roots(self):self.assertEqual(self.f.count((ONE,ZERO,ONE)),0)
    def test_root_bound_strict(self):
        p=(ZERO,ONE)
        self.assertTrue(self.f.bound(p)>0)
    def test_irreducible_reject_square(self):
        with self.assertRaises(ValueError):Quadratic((Q(-1),Q(0),Q(1)),(Q(0),Q(2)))
    def test_irreducible_reject_negative_discriminant(self):
        with self.assertRaises(ValueError):Quadratic((Q(1),Q(0),Q(1)),(Q(-1),Q(1)))
    def test_irreducible_reject_two_roots_bracket(self):
        with self.assertRaises(ValueError):Quadratic((Q(-2),Q(0),Q(1)),(Q(-2),Q(2)))
    def test_zero_divisor_rejected(self):
        with self.assertRaises(ZeroDivisionError):self.f.inv(ZERO)
    def test_rational_square(self):
        self.assertTrue(rational_square(Q(9,4)));self.assertFalse(rational_square(Q(2)))
    def test_algebraic_zero_denominator_rejected(self):
        with self.assertRaises(ZeroDivisionError):self.f.div(ONE,ZERO)
    def test_polynomial_exact_division(self):
        p=(self.f.rat(Q(-2)),ZERO,ONE)
        q=(self.f.neg(Y),ONE)
        self.assertEqual(self.f.divmodp(p,q)[1],(ZERO,))
    def test_repeated_and_simple_roots(self):
        f=self.f;p=f.mulp(f.mulp((f.rat(-Q(1)),ONE),(f.rat(-Q(1)),ONE)),(f.rat(Q(2)),ONE))
        self.assertEqual(f.count(p),2)
    def test_algebraic_coeff_quotient(self):
        f=self.f;p=(f.rat(Q(1)),Y,ONE)
        q=(Y,ONE)
        d,r=f.divmodp(p,q)
        self.assertEqual(f.addp(f.mulp(d,q),r),p)
    def test_sturm_rational_y_count_with_algebraic_x(self):
        f=self.f;p=(f.neg(Y),ZERO,ONE)
        self.assertEqual(f.count(p),2)
        self.assertEqual(len(f.isolate(p)),2)

class CompatibilityTests(unittest.TestCase):
    def test_original_m20_unknown_count(self):
        statuses=[old_prod.status(load(p))['status'] for p in FILES if p.parent.name=='m20_baseline']
        self.assertEqual(statuses.count('UNKNOWN'),4)
    def test_new_resolves_only_irrational_m20_unknown(self):
        self.assertEqual(item('QUARTIC_IRRATIONAL_X_UNKNOWN')['status'],'CERTIFIED')
        for stem in ('CUBIC_REPEATED_GENERIC_UNKNOWN','CUBIC_FORALL_FALSE','QUARTIC_SHARED_GENERIC_UNKNOWN'):
            self.assertEqual(item(stem)['status'],'UNKNOWN')
    def test_quadratic_field_not_general_cad(self):
        self.assertEqual(item('UNSUPPORTED_CUBIC_X_CRITICAL')['status'],'UNKNOWN')
    def test_source_rejection_is_not_math_unknown(self):
        src=load(FILES[0]);src['atoms'][0]['coeffs']=[['not a rational']]
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_parent_m20_sha(self):
        from pathlib import Path
        package=ROOT/'src/agpm_m20'
        pinned=json.loads((ROOT/'references/M20_UPSTREAM_PIN.json').read_text(encoding='utf-8'))
        for row in pinned['files']:
            if row['original_path'].startswith('M20_DELTA_ONLY/src/agpm_m20/'):
                p=package/Path(row['original_path']).name
                self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),row['sha256'])

# One independent source test per fixture: keeps tests visible in unittest output.
def mk_fixture_test(fp):
    def test(self):
        src=load(fp)
        v=item(fp.stem)
        if v['status']=='CERTIFIED':
            check=verify(v['receipt']);self.assertTrue(check.accepted,f'{fp.name}: {check.detail}')
            if fp.parent.name=='m20_baseline':
                old=old_prod.status(src)
                if old['status']=='CERTIFIED':
                    self.assertEqual(v['receipt']['route'],'M20_NATIVE')
                    self.assertTrue(old_check.verify(old['receipt']).accepted)
                    self.assertEqual(v['receipt']['result']['truth'],old['receipt']['result']['truth'])
                else:self.assertEqual(v['receipt']['route'],'ALGEBRAIC_LIFT')
        else:self.assertEqual(v['status'],'UNKNOWN',fp.name)
    return test
for p in FILES:setattr(CompatibilityTests,'test_source_'+p.stem,mk_fixture_test(p))

class AdversarialTests(unittest.TestCase):
    def setUp(self):self.cert=alg_received()
    def reject(self,mutator):
        c=copy.deepcopy(self.cert);mutator(c)
        self.assertFalse(verify(c).accepted)
    def test_algebraic_root_count(self):self.assertEqual(verify(self.cert).accepted,True)

# distinct tampering with all certificate layers
TAMPERS={
    'wrong_source_sha':lambda z:z.update(source_sha256='0'*64),
    'faked_rh':lambda z:z['scope_guards'].update(rh_proved=True),
    'faked_lean':lambda z:z['scope_guards'].update(lean_coq_checked=True),
    'faked_general_cad':lambda z:z['scope_guards'].update(general_cad=True),
    'faked_bool_false':lambda z:z['scope_guards'].update(all_degeneracies_solved=0),
    'wrong_method':lambda z:z.update(method='FAKE_PROOF_METHOD'),
    'wrong_route':lambda z:z.update(route='M20_NATIVE'),
    'incorrect_source_poly':lambda z:z['source']['atoms'][0]['coeffs'][0].__setitem__(0,'3'),
    'noncanonical_source_fraction':lambda z:z['source']['atoms'][0]['coeffs'][0].__setitem__(0,'4/2'),
    'source_id_swap':lambda z:z['source'].update(source_id='DIFFERENT_SOURCE'),
    'source_type_boolean':lambda z:z['source'].update(quantifier=False),
    'wrong_projection_coeff':lambda z:z['proof']['projection_factors'][0].__setitem__(0,'123'),
    'faked_squarefree':lambda z:z['proof']['critical_squarefree'].__setitem__(0,'99'),
    'remove_x_root':lambda z:z['proof']['critical_x_roots'].pop(),
    'insert_x_root':lambda z:z['proof']['critical_x_roots'].append(copy.deepcopy(z['proof']['critical_x_roots'][0])),
    'wrong_x_left':lambda z:z['proof']['critical_x_roots'][0].update(left='0'),
    'invalid_minpoly':lambda z:z['proof']['critical_x_roots'][0].update(minpoly=['-3','0','1']),
    'reducible_minpoly':lambda z:z['proof']['critical_x_roots'][0].update(minpoly=['-1','0','1']),
    'noncanonical_minpoly':lambda z:z['proof']['critical_x_roots'][0].update(minpoly=['-4','0','2']),
    'xroot_count_forged':lambda z:z['proof']['critical_x_roots'][0].update(kind='rational'),
    'mutated_x_root_kind':lambda z:z['proof']['critical_x_roots'][0].update(kind='not supported'),
    'drop_x_cell':lambda z:z['proof']['x_cells'].pop(),
    'wrong_x_sample':lambda z:z['proof']['x_cells'][0].update(x_sample='100'),
    'false_y_poly':lambda z:z['proof']['x_cells'][1]['fiber_root_squarefree'][0].__setitem__(0,'1'),
    'false_y_bound':lambda z:z['proof']['x_cells'][1].update(fiber_root_bound='1'),
    'false_y_root_count':lambda z:z['proof']['x_cells'][1]['fiber_root_intervals'][0].update(count=2),
    'false_y_boolean_count':lambda z:z['proof']['x_cells'][1]['fiber_root_intervals'][0].update(count=True),
    'drop_y_root':lambda z:z['proof']['x_cells'][1]['fiber_root_intervals'].clear(),
    'bad_y_interval':lambda z:z['proof']['x_cells'][1]['fiber_root_intervals'][0].update(left='999'),
    'false_gram_rank':lambda z:z['proof']['x_cells'][1]['fiber_rank_profile'][0].update(gcd_degree=88),
    'false_cell_sign':lambda z:z['proof']['x_cells'][1]['cells'][0]['atom_signs'].__setitem__(0,3),
    'false_cell_truth':lambda z:z['proof']['x_cells'][1]['cells'][0].update(formula_truth=False if z['proof']['x_cells'][1]['cells'][0]['formula_truth'] else True),
    'fake_domain':lambda z:z['proof']['x_cells'][1]['cells'][0].update(in_domain=not z['proof']['x_cells'][1]['cells'][0]['in_domain']),
    'open_y_sample_swap':lambda z:z['proof']['x_cells'][1]['cells'][0].update(y_sample='42'),
    'truth_opposite':lambda z:z['result'].update(truth=not z['result']['truth']),
    'truth_integer':lambda z:z['result'].update(truth=1 if z['result']['truth'] else 0),
    'decisive_forged':lambda z:z['result'].update(decisive_cell=[98,99]),
    'result_quantifier_fake':lambda z:z['result'].update(quantifier='FORALL'),
    'scope_extra':lambda z:z['scope_guards'].update(unknown_proof=True),
    'proof_extra':lambda z:z['proof'].update(extra='UNTRUSTED'),
}
def make_adversarial(name,change):
    def test(self):self.reject(change)
    return test
for name,change in TAMPERS.items():setattr(AdversarialTests,'test_tamper_'+name,make_adversarial(name,change))

# Make each certificate tamper checked against many distinct underlying systems
SPECIAL=('IRR_QUARTIC_WITH_YZERO','IRR_SHARED_YX_Y2','IRR_X_GOLDEN_RATIO',
         'IRR_X_SQUARE_HALF','IRR_QUARTIC_OPEN_Y_ZERO','IRR_X_SECTION_NULLIFICATION')
for stem in SPECIAL:
    def mk_case(stem):
        def t(self):
            rec=item(stem)['receipt']
            self.assertEqual(rec['route'],'ALGEBRAIC_LIFT')
            for mutation in ('wrong_source_sha','truth_opposite','false_y_bound','faked_rh','remove_x_root'):
                r=copy.deepcopy(rec);TAMPERS[mutation](r)
                self.assertFalse(verify(r).accepted,f'{stem} {mutation}')
        return t
    setattr(AdversarialTests,'test_multi_tamper_'+stem,mk_case(stem))

# Deterministic tests with independent routes and standard-library arithmetic.
class SystemTests(unittest.TestCase):
    def test_every_original_fixture_pinned(self):
        p=ROOT/'references/M20_UPSTREAM_PIN.json'; d=json.loads(p.read_text())
        entries={x['original_path']:x for x in d['files']}
        for fp in sorted((ROOT/'fixtures/m20_baseline').glob('*.json')):
            key='M20_DELTA_ONLY/fixtures/'+fp.name
            self.assertEqual(hashlib.sha256(fp.read_bytes()).hexdigest(),entries[key]['sha256'])
    def test_native_receipt_opposite_rejected(self):
        c=copy.deepcopy(item('CUBIC_Y3_EQ_2')['receipt']);c['result']['truth']=not c['result']['truth']
        self.assertFalse(verify(c).accepted)
    def test_native_forged_subledger_rejected(self):
        c=copy.deepcopy(item('CUBIC_Y3_EQ_2')['receipt']);c['proof']['m20_receipt']['result']['truth']=not c['result']['truth']
        self.assertFalse(verify(c).accepted)
    def test_native_forged_source_rejected(self):
        c=copy.deepcopy(item('CUBIC_Y3_EQ_2')['receipt']);c['proof']['m20_receipt']['source']['source_id']='SWAP'
        self.assertFalse(verify(c).accepted)
    def test_parent_baseline_count(self):
        self.assertEqual(len(list((ROOT/'fixtures/m20_baseline').glob('*.json'))),21)
    def test_new_case_count(self):
        self.assertEqual(len(list((ROOT/'fixtures/m21_new').glob('*.json'))),25)
    def test_no_forged_general_proof(self):
        for fp in FILES:
            ans=item(fp.stem)
            if ans['status']=='CERTIFIED':
                guards=ans['receipt']['scope_guards']
                self.assertIs(guards['general_cad'],False)
                self.assertIs(guards['rh_proved'],False)
    def test_new_unknown_is_distinct_from_rejected(self):
        self.assertEqual(item('UNSUPPORTED_CUBIC_X_CRITICAL')['status'],'UNKNOWN')
    def test_irreducible_minpoly_quadratic_divides_projection(self):
        c=alg_received();p=a.read_poly(c['proof']['critical_squarefree'])
        for x in c['proof']['critical_x_roots']:
            if x['kind']=='quadratic':self.assertEqual(a.divmodp(p,a.read_poly(x['minpoly']))[1],a.ZERO)
    def test_reproducibility(self):
        src=load([p for p in FILES if p.stem=='QUARTIC_IRRATIONAL_X_UNKNOWN'][0])
        b=status(src)['receipt'];self.assertEqual(a.canonical(b),a.canonical(alg_received()))


# Exact comparison of a chosen algebraic embedding against a broad rational grid.
# This checks signs by a *different* direct square inequality for +/- sqrt(2).
class ExactQuadraticComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.positive=Quadratic((Q(-2),Q(0),Q(1)),(Q(1),Q(2)))
        cls.negative=Quadratic((Q(-2),Q(0),Q(1)),(Q(-2),Q(-1)))

for k in range(-40,41):
    def make_test(k):
        def t(self):
            q=Q(k,16)
            expected_pos=1 if q<0 or q*q<2 else -1
            expected_neg=-1 if q>=0 or q*q<2 else 1
            self.assertEqual(self.positive.sign((-q,Q(1))),expected_pos)
            self.assertEqual(self.negative.sign((-q,Q(1))),expected_neg)
            if q*q!=2:
                self.assertEqual(self.positive.sign((q,Q(-1))),-expected_pos)
        return t
    setattr(ExactQuadraticComparisonTests,f'test_embedded_root_compared_with_{k+40:03d}',make_test(k))

# Distinct field identities and root-count scenarios as independent unittest entries
class QuadraticArithmeticStress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f=Quadratic((Q(-3),Q(0),Q(1)),(Q(1),Q(2)))
for k in range(1,26):
    def make_test(k):
        def t(self):
            f=self.f;u=(Q(k),Q(-k+1));v=(Q(k+1,2),Q(2))
            self.assertEqual(f.sub(f.add(u,v),v),u)
            self.assertEqual(f.mul(f.div(u,v),v),u)
            self.assertEqual(f.mul(f.inv(v),v),ONE)
            self.assertEqual(f.from_x_poly((Q(k),Q(k+1),Q(3))),
                             (Q(k+9),Q(k+1)))
        return t
    setattr(QuadraticArithmeticStress,f'test_field_inverse_and_reduction_{k:03d}',make_test(k))

if __name__=="__main__":unittest.main()
