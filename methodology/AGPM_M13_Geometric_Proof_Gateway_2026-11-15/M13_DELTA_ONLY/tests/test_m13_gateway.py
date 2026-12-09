"""Adversarial semantic transfer tests for M13 gateway."""
import copy,hashlib,json,random,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m13.producer import make_receipt,finite_audit,canonical
from agpm_m13.independent_checker import check
FIX={}
for p in (ROOT/'fixtures').glob('*.json'):
    FIX[p.stem]=json.loads(p.read_text('utf-8'))
PROOFS={
 'global_exclusion':('GLOBAL_DISJOINT',{'nonnegative_multipliers':['1','1']}),
 'global_inclusion':('GLOBAL_INCLUDED',{'row_multipliers':[['1','0'],['0','1']]}),
 'global_witness':('GLOBAL_WITNESS',{'source_point':['1','0']}),
 'multistage_exclusion':('GLOBAL_DISJOINT',{'nonnegative_multipliers':['2','1']}),
 'finite_information_loss':('FINITE_AUDIT',None),
 'finite_injective':('FINITE_AUDIT',None)
}

def receipt(name):
    mode,proof=PROOFS[name]
    return make_receipt(FIX[name],mode,copy.deepcopy(proof))

def rejected(source,cert):return not check(source,cert).accepted

class Good(unittest.TestCase):
    def test_all_reference_cases(self):
        for name in PROOFS:
            with self.subTest(name=name):self.assertTrue(check(FIX[name],receipt(name)).accepted)
    def test_partial_collision_not_full_source(self):
        c=receipt('finite_information_loss')['proof']
        self.assertTrue(c['image_full'])
        self.assertFalse(c['source_full'])
        self.assertFalse(c['saturated'])
        self.assertTrue(c['fiber_collision'])
        self.assertEqual(c['witness_index'],0)
    def test_injective_audit(self):
        c=receipt('finite_injective')['proof']
        self.assertTrue(c['saturated']);self.assertTrue(c['source_full']);self.assertTrue(c['image_full'])
    def test_exact_source_digest(self):
        s=FIX['global_exclusion'];c=receipt('global_exclusion')
        self.assertEqual(len(c['source_sha256']),64)
        self.assertTrue(check(s,c).accepted)
    def test_infinite_vs_finite(self):
        self.assertEqual(FIX['global_exclusion']['scope'],'ALL_REALS')
        self.assertEqual(FIX['finite_information_loss']['scope'],'DECLARED_FINITE_SET')
    def test_source_bits(self):
        self.assertFalse(FIX['global_exclusion']['points'])

class FailClosed(unittest.TestCase):
    def setUp(self):
        self.s=copy.deepcopy(FIX['global_exclusion'])
        self.c=receipt('global_exclusion')
    def badproof(self,patch):
        c=copy.deepcopy(self.c);patch(c);self.assertTrue(rejected(self.s,c))
    def test_wrong_lambda(self):self.badproof(lambda c:c['proof']['nonnegative_multipliers'].__setitem__(1,'2'))
    def test_negative_lambda(self):self.badproof(lambda c:c['proof']['nonnegative_multipliers'].__setitem__(0,'-1'))
    def test_zero_margin(self):self.badproof(lambda c:c['proof']['nonnegative_multipliers'].__setitem__(0,'0'))
    def test_fake_rh(self):self.badproof(lambda c:c['scope_guards'].__setitem__('rh_proved',True))
    def test_fake_formalization(self):self.badproof(lambda c:c['scope_guards'].__setitem__('external_formalization_recompiled',True))
    def test_guards_integer_forgery(self):self.badproof(lambda c:c['scope_guards'].__setitem__('rh_proved',0))
    def test_fake_claim(self):self.badproof(lambda c:c.__setitem__('claim','RH_PROVED'))
    def test_fake_mode(self):self.badproof(lambda c:c.__setitem__('mode','GLOBAL_GENERAL_THEOREM'))
    def test_bad_hash(self):self.badproof(lambda c:c.__setitem__('source_sha256','f'*64))
    def test_extra_key(self):self.badproof(lambda c:c.__setitem__('global_proved',True))
    def test_extra_proof(self):self.badproof(lambda c:c['proof'].__setitem__('new_axiom',True))
    def test_hash_source_tamper(self):
        s=copy.deepcopy(self.s);s['constraints'][0]['bound']='-2'
        self.assertTrue(rejected(s,self.c))
    def test_tamper_with_matching_digest_insufficient(self):
        s=copy.deepcopy(self.s);s['target'][0]['coeffs']=['-1']
        c=make_receipt(s,'GLOBAL_DISJOINT',{'nonnegative_multipliers':['1','1']})
        self.assertTrue(rejected(s,c))
    def test_missing_map(self):
        s=copy.deepcopy(self.s);s['projection_chain']=[]
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_floating_coeff(self):
        s=copy.deepcopy(self.s);s['source_constraints']='x'
        self.assertTrue(rejected(s,self.c))
    def test_noncanonical_fraction(self):
        s=copy.deepcopy(self.s);s['constraints'][0]['bound']='-2/2'
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_floating_point(self):
        s=copy.deepcopy(self.s);s['constraints'][0]['bound']=0.5
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_large_fraction(self):
        s=copy.deepcopy(self.s);s['constraints'][0]['bound']=str(2**260)
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_wrong_scope(self):
        s=copy.deepcopy(self.s);s['scope']='DECLARED_FINITE_SET'
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_fake_real_points(self):
        s=copy.deepcopy(self.s);s['points']=[['1','0']]
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_missing_target_row(self):
        s=copy.deepcopy(self.s);s['target']=[]
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_strict_inequality_rejected(self):
        s=copy.deepcopy(self.s);s['target'][0]['relation']='<'
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_wrong_dimension(self):
        s=copy.deepcopy(self.s);s['dimension']=3
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_unrecognized_geometry(self):
        s=copy.deepcopy(self.s);s['theory']='NONLINEAR'
        self.assertTrue(rejected(s,make_receipt(s,'GLOBAL_DISJOINT',self.c['proof'])))
    def test_unbounded_claim_rejected(self):
        c=copy.deepcopy(self.c);c['scope_guards']['unrestricted_geometric_theorem']=True
        self.assertTrue(rejected(self.s,c))

class Inclusion(unittest.TestCase):
    def setUp(self):
        self.s=FIX['global_inclusion'];self.c=receipt('global_inclusion')
    def test_good(self):self.assertTrue(check(self.s,self.c).accepted)
    def test_bad_row_count(self):
        c=copy.deepcopy(self.c);c['proof']['row_multipliers'].pop()
        self.assertFalse(check(self.s,c).accepted)
    def test_bad_multiplier_sign(self):
        c=copy.deepcopy(self.c);c['proof']['row_multipliers'][0][0]='-1'
        self.assertFalse(check(self.s,c).accepted)
    def test_bad_bound(self):
        s=copy.deepcopy(self.s);s['target'][1]['bound']='1'
        c=make_receipt(s,'GLOBAL_INCLUDED',self.c['proof'])
        self.assertFalse(check(s,c).accepted)
    def test_invalid_algebra(self):
        c=copy.deepcopy(self.c);c['proof']['row_multipliers'][1]=['1','0']
        self.assertFalse(check(self.s,c).accepted)
    def test_bad_witness(self):
        s=FIX['global_witness'];c=receipt('global_witness')
        c['proof']['source_point']=['-1','0']
        self.assertFalse(check(s,c).accepted)

class Finite(unittest.TestCase):
    def setUp(self):self.s=FIX['finite_information_loss'];self.c=receipt('finite_information_loss')
    def test_equality_fake(self):
        c=copy.deepcopy(self.c);c['proof']['source_full']=True
        self.assertFalse(check(self.s,c).accepted)
    def test_fake_saturated(self):
        c=copy.deepcopy(self.c);c['proof']['saturated']=True
        self.assertFalse(check(self.s,c).accepted)
    def test_fake_image_full(self):
        c=copy.deepcopy(self.c);c['proof']['image_full']=False
        self.assertFalse(check(self.s,c).accepted)
    def test_fake_witness(self):
        c=copy.deepcopy(self.c);c['proof']['witness_index']=1
        self.assertFalse(check(self.s,c).accepted)
    def test_duplicate_points(self):
        s=copy.deepcopy(self.s);s['points'].append(['0','0'])
        self.assertFalse(check(s,make_receipt(s,'FINITE_AUDIT')).accepted)
    def test_wrong_domain_mode(self):
        c=copy.deepcopy(self.c);c['mode']='GLOBAL_DISJOINT';c['claim']='NO_SOURCE_POINT_MAPS_INTO_TARGET'
        self.assertFalse(check(self.s,c).accepted)
    def test_nonboolean_numeric_field(self):
        c=copy.deepcopy(self.c);c['proof']['image_full']=1
        self.assertFalse(check(self.s,c).accepted)
    def test_nonint_witness(self):
        c=copy.deepcopy(self.c);c['proof']['witness_index']=True
        self.assertFalse(check(self.s,c).accepted)
    def test_empty_points(self):
        s=copy.deepcopy(self.s);s['points']=[]
        self.assertFalse(check(s,make_receipt(s,'FINITE_AUDIT')).accepted)

class Differential(unittest.TestCase):
    def test_randomized_injectivity_and_false_claims(self):
        rng=random.Random(2089)
        for i in range(64):
            s=copy.deepcopy(FIX['finite_information_loss'])
            s['points']=[['0','0'],['0',str(1+i)]]
            c=make_receipt(s,'FINITE_AUDIT')
            self.assertTrue(check(s,c).accepted)
            c['proof']['source_full']=not c['proof']['source_full']
            self.assertFalse(check(s,c).accepted)
    def test_randomized_farkas_scaling(self):
        for n in range(1,65):
            s=FIX['global_exclusion']
            c=make_receipt(s,'GLOBAL_DISJOINT',{'nonnegative_multipliers':[str(n),str(n)]})
            self.assertTrue(check(s,c).accepted)
    def test_randomized_inclusion_slack(self):
        for n in range(3,40):
            s=copy.deepcopy(FIX['global_inclusion']);s['target'][1]['bound']=str(n)
            c=make_receipt(s,'GLOBAL_INCLUDED',{'row_multipliers':[['1','0'],['0','1']]})
            self.assertTrue(check(s,c).accepted)

if __name__=='__main__':unittest.main()
