"""M10 exact bounded 2..4 real-fiber quantifier trees: unit & adversarial tests.

These are finite software checks, not Lean formalization or open-problem proofs.
"""
from __future__ import annotations
import copy,json,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m9_mixed import make_m9_certificate
from eml_t2a.agpm.m9_checker import verify_m9_certificate
from eml_t2a.agpm.m10_tree import make_m10_certificate,M10Affine
from eml_t2a.agpm.m10_checker import verify_m10_certificate

B=((F(1),F(2)),(F(1),F(2)))
IV=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)

def L(a,b=0,relation='le'):
    return LinearBound(tuple(F(t) for t in a),F(b),relation)

def make(prefix='EEE',mode='PROJECT',**opts):
    data={'base_axes':B,'fiber_intervals':(IV,)*len(prefix),'cells':CELL,
          'prefix':prefix,'mode':mode,'pi_terms':12,'depth':1}
    data.update(opts)
    return make_m10_certificate(FORM,**data)

def accepted(c):
    result=verify_m10_certificate(c)
    if not result.accepted:raise AssertionError(str(result))
    return result.verdict

def proven(c):return c['claim']!='UNKNOWN'

# Three E fibers with selected order [1, 2, 0] and 88 rows vs 163.
OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),
      L((-1,2,0,1,1),-1),L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
OPT4=(L((0,-2,0,2,-2,-1),-1,'lt'),L((2,2,-2,0,-1,2),1),
      L((1,0,0,-1,-2,2),2))

class M10SemanticTests(unittest.TestCase):
    def test_01_bare_three_prefixes(self):
        for p in ('EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA'):
            self.assertEqual(accepted(make(p,'ALL_BASE')),'ACCEPTED_M10_ALL_BASE_PREFIX_PROVED')
    def test_02_bare_four_prefixes(self):
        for mask in range(16):
            p=''.join('E' if mask>>i&1 else 'A' for i in range(4))
            self.assertTrue(proven(make(p,'PROJECT')))
    def test_03_all_sources_impossible(self):
        for p in ('EEE','AAA','AEA','EAE','EAA'):
            self.assertTrue(proven(make(p,'NO_BASE',constraints=(L((0,0,0,0,0),0,'lt'),))))
    def test_04_true_not_no(self):self.assertEqual(accepted(make('EEE','NO_BASE')),'UNRESOLVED_ONLY')
    def test_05_source_witness_valid(self):
        p=make('AEA','SOURCE_POINT',base_point=(F(3,2),F(3,2)))
        self.assertTrue(proven(p));accepted(p)
    def test_06_source_upper_boundary_excluded(self):
        self.assertEqual(accepted(make('AEA','SOURCE_POINT',base_point=(F(2),F(3,2)))),'UNRESOLVED_ONLY')
    def test_07_invalid_original_geometry_unknown(self):
        b=((F(-1),F(1)),B[1]);self.assertEqual(accepted(make('EEE','ALL_BASE',base_axes=b)),'UNRESOLVED_ONLY')
    def test_08_original_geometry_empty(self):
        b=((F(20),F(21)),B[1]);self.assertTrue(proven(make('EEE','NO_BASE',base_axes=b)))
    def test_09_explicit_triple_good(self):
        c=make('EEE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),
               fiber_points=(F(1,2),)*3)
        self.assertTrue(proven(c));accepted(c)
    def test_10_explicit_wrong_unsound(self):
        c=make('EEE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),
               fiber_points=(F(1),F(1,2),F(1,2)))
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_11_allE_explicit_disallowed_mixed(self):
        with self.assertRaises(ValueError):make('EAE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),fiber_points=(F(0),)*3)
    def test_12_lt_two_axis_distinct(self):
        # third quantified coordinate is unused -> p[:2] semantics retained.
        cs=(L((0,0,1,-1,0),0,'lt'),)
        truth={'EE':True,'EA':False,'AE':True,'AA':False}
        for p in ('EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA'):
            c=make(p,'ALL_BASE',constraints=cs)
            self.assertEqual(proven(c),truth[p[:2]],p)
            accepted(c)
    def test_13_eq_two_axis(self):
        eq=(L((0,0,1,-1,0)),L((0,0,-1,1,0)))
        for p in ('EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA'):
            self.assertEqual(proven(make(p,'ALL_BASE',constraints=eq)), p[:2] in ('EE','AE'),p)
    def test_14_strict_open_upper_forall(self):
        self.assertTrue(proven(make('AAAA','ALL_BASE',constraints=(L((0,0,0,0,0,1),-1,'lt'),))))
    def test_15_strict_closed_lower_forall(self):
        self.assertTrue(proven(make('AAAA','NO_BASE',constraints=(L((0,0,0,0,0,-1),0,'lt'),))))
    def test_16_outer_upper_excluded_exists(self):
        self.assertTrue(proven(make('EEEE','NO_BASE',constraints=(L((0,0,0,0,0,-1),1),))))
    def test_17_exists_not_uniform_forall(self):
        # exists y forall z: z <= y fails with y<1 and z approaching 1
        cs=(L((0,0,-1,1,0)),)
        self.assertTrue(proven(make('EAE','NO_BASE',constraints=cs)))
    def test_18_forall_then_exists(self):
        # forall y exists z: y < z works for every y < 1
        cs=(L((0,0,1,-1,0),0,'lt'),)
        self.assertTrue(proven(make('AEE','ALL_BASE',constraints=cs)))
    def test_19_forall_then_exists_cannot_gap(self):
        cs=(L((0,0,1,-1,0),F(1,3),'lt'),)
        self.assertTrue(proven(make('AEE','NO_BASE',constraints=cs)))
    def test_20_free_last_quantifier_propagates(self):
        for p in ('EEAA','EAEA','AAEE','AEAE'):
            cs=(L((0,0,1,-1,0,0),0,'lt'),)
            expected={'EEAA':True,'EAEA':False,'AAEE':False,'AEAE':True}[p]
            self.assertEqual(proven(make(p,'ALL_BASE',constraints=cs)),expected)
    def test_21_split_empty_halfopen(self):
        c=make('EEE','NO_BASE',constraints=(L((1,0,0,0,0),-F(3,2),'lt'),L((-1,0,0,0,0),F(3,2))),
               depth=1)
        self.assertTrue(proven(c));accepted(c)
    def test_22_no_split_unknown(self):
        c=make('EEE','NO_BASE',constraints=(L((1,0,0,0,0),-F(3,2),'lt'),L((-1,0,0,0,0),F(3,2))),
               depth=0)
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_23_project_only_not_exist(self):
        c=make('AAA','PROJECT',constraints=(L((0,0,0,0,0),0,'lt'),))
        self.assertTrue(proven(c));self.assertIn('PROJECTION_ONLY',c['claim']);accepted(c)
    def test_24_two_base_more_dimensions(self):
        a=B+((F(0),F(1)),(F(0),F(1)))
        c=make('EAE','ALL_BASE',base_axes=a,constraints=(M10Affine((F(0),)*7,F(0)),))
        self.assertTrue(proven(c));accepted(c)
    def test_27_maximum_eight_dimensional_source(self):
        a=B+(IV,IV)
        c=make('EEEE','ALL_BASE',base_axes=a,
               constraints=(M10Affine((F(0),)*8,F(0)),))
        self.assertTrue(proven(c));accepted(c)
    def test_28_eight_dimensional_explicit_witness(self):
        a=B+(IV,IV)
        c=make('EEEE','EXPLICIT_TUPLE',base_axes=a,
               base_point=(F(3,2),F(3,2),F(1,2),F(1,2)),
               fiber_points=(F(1,2),)*4,
               constraints=(M10Affine((F(0),)*8,F(0)),))
        self.assertTrue(proven(c));accepted(c)
    def test_25_projective_cell_no_fake_angular_sector(self):
        c=make('EEE','PROJECT');self.assertEqual(c['transport']['native_inner_microcell'],'NOT_CERTIFIED')
        accepted(c)
    def test_26_empty_source_predicate_not_fixed_by_fiber(self):
        c=make('EEE','NO_BASE',constraints=(L((0,0,0,0,0)),),base_axes=((F(20),F(21)),B[1]))
        self.assertTrue(proven(c));accepted(c)

class M10OptimizationTests(unittest.TestCase):
    def test_01_legitimate_best_three_e(self):
        c=make('EEE','PROJECT',constraints=OPT3)
        self.assertEqual(c['selected_order'],[1,2,0]);self.assertEqual(c['plans'][0]['cost']['total_rows'],163)
        self.assertEqual(next(x['cost']['total_rows'] for x in c['plans'] if x['order']==[1,2,0]),88)
        accepted(c)
    def test_02_four_e_alternative_better(self):
        c=make('EEEE','PROJECT',constraints=OPT4)
        self.assertNotEqual(c['selected_order'],[0,1,2,3])
        self.assertLess(min(x['cost']['total_rows'] for x in c['plans'] if x['status']=='EXACT'),
                        c['plans'][0]['cost']['total_rows']);accepted(c)
    def test_03_no_mixed_order_swaps(self):
        c=make('EAEA','PROJECT');self.assertEqual(len(c['plans']),1)
        self.assertEqual(c['selected_order'],[0,1,2,3])
    def test_04_only_same_type_swaps(self):
        c=make('EEAA','PROJECT');self.assertEqual(len(c['plans']),4)
        self.assertTrue(all(x['order'][:2] in ([0,1],[1,0]) and x['order'][2:] in ([2,3],[3,2]) for x in c['plans']))
    def test_05_allE_has_24_legal_plans(self):
        c=make('EEEE','PROJECT');self.assertEqual(len(c['plans']),24)
    def test_06_costs_are_not_wall_time(self):
        c=make('EEE','PROJECT');self.assertNotIn('elapsed_seconds',c['plans'][0]['cost'])
    def test_07_admissible_equal_prefix_replay(self):
        c=make('EEAA','PROJECT',constraints=(L((0,0,1,-1,1,-1)),))
        self.assertTrue(proven(c));accepted(c)
    def test_08_allA_allows_commuting(self):
        c=make('AAAA','PROJECT');self.assertEqual(len(c['plans']),24)
    def test_09_cost_metric_positive(self):
        c=make('EEE','PROJECT',constraints=OPT3)
        self.assertGreater(c['plans'][0]['cost']['coefficient_bits'],0)
    def test_10_m9_two_fiber_random_agreement(self):
        rand=random.Random(100972)
        for p in ('EE','EA','AE','AA'):
            for _ in range(30):
                cs=tuple(L([rand.choice((-1,0,1)) for _ in range(4)],rand.randint(-1,1),rand.choice(('le','lt'))) for _ in range(rand.randint(1,3)))
                m9=make_m9_certificate(FORM,base_axes=B,fiber_y=IV,fiber_z=IV,cells=CELL,
                                       constraints=cs,prefix=p,mode='PROJECT')
                m10=make(p,'PROJECT',constraints=cs)
                self.assertTrue(verify_m9_certificate(m9).accepted)
                self.assertTrue(verify_m10_certificate(m10).accepted)
                for v in ((F(1),F(1)),(F(3,2),F(3,2)),(F(199,100),F(101,100))):
                    def ok(r):
                        return all((F(x['bias'])+sum((F(q)*y for q,y in zip(x['coeffs'],v)),F(0))) < 0 if x['relation']=='lt'
                                   else (F(x['bias'])+sum((F(q)*y for q,y in zip(x['coeffs'],v)),F(0)))<=0
                                   for x in r)
                    self.assertEqual(ok(m9['reduction']['stage2']),ok(m10['stages'][-1]['rows']))
    def test_11_shuffle_all_e_semantic_equivalence(self):
        c=make('EEE','PROJECT',constraints=OPT3)
        self.assertEqual(accepted(c),'ACCEPTED_M10_EXACT_BOUNDED_PREFIX_PROJECTION_ONLY')
        self.assertEqual(len(c['plans']),6)
    def test_12_pure_universal_less_cost(self):
        c=make('AAA','PROJECT',constraints=OPT3)
        self.assertEqual(len(c['plans']),6);self.assertTrue(all(x['status']=='EXACT' for x in c['plans']))

class M10InputTests(unittest.TestCase):
    def test_01_too_few_fibers(self):
        with self.assertRaises(ValueError):make('E')
    def test_02_too_many_fibers(self):
        with self.assertRaises(ValueError):make('EEEEE')
    def test_03_prefix_mismatch(self):
        with self.assertRaises(ValueError):make('EE',fiber_intervals=(IV,)*3)
    def test_04_prefix_bad_letter(self):
        with self.assertRaises(ValueError):make('EXE')
    def test_05_invalid_reversed_interval(self):
        with self.assertRaises(ValueError):make('EEE',fiber_intervals=(IV,(F(1),F(0)),IV))
    def test_06_float_fiber(self):
        with self.assertRaises((TypeError,ValueError)):make('EEE',fiber_intervals=(IV,(0.0,F(1)),IV))
    def test_07_wrong_affine_arity(self):
        with self.assertRaises(ValueError):make('EEE',constraints=(L((1,1,1,1)),))
    def test_08_too_many_constraints(self):
        with self.assertRaises(ValueError):make('EEE',constraints=(L((0,0,0,0,0)),)*13)
    def test_09_bad_pi_terms(self):
        with self.assertRaises(ValueError):make('EEE',pi_terms=0)
    def test_10_bad_mode(self):
        with self.assertRaises(ValueError):make('EEE',mode='GRH_PROVED')
    def test_11_bad_depth(self):
        with self.assertRaises(ValueError):make('EEE',depth=3)
    def test_12_bad_base_dimension(self):
        with self.assertRaises(ValueError):make('EEE',base_axes=(B[0],))
    def test_13_witness_missing(self):
        with self.assertRaises(ValueError):make('EEE','SOURCE_POINT')
    def test_14_unexpected_witness(self):
        with self.assertRaises(ValueError):make('EEE','ALL_BASE',base_point=(F(1),F(1)))
    def test_15_float_witness(self):
        with self.assertRaises(ValueError):make('EEE','SOURCE_POINT',base_point=(1.5,F(3,2)))
    def test_16_missing_fiber_tuple(self):
        with self.assertRaises(ValueError):make('EEE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)))
    def test_17_mixed_tuple_rejected(self):
        with self.assertRaises(ValueError):make('EAE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),fiber_points=(F(0),)*3)
    def test_18_unknown_fiber_output_without_cert(self):
        c=make('EE','NO_BASE');self.assertIsNone(c['proof']);self.assertEqual(accepted(c),'UNRESOLVED_ONLY')

TAMPERS={
    'claim':lambda c:c.__setitem__('claim','RH_PROVED'),
    'prefix':lambda c:c.__setitem__('prefix','AEE'),
    'scope':lambda c:c.__setitem__('scope','GLOBAL_GRH'),
    'schema':lambda c:c.__setitem__('schema','agpm-m9'),
    'extra':lambda c:c.__setitem__('unlicensed',True),
    'selected':lambda c:c.__setitem__('selected_order',[0,1,2]),
    'missing_plan':lambda c:c['plans'].pop(),
    'false_cost':lambda c:c['plans'][0]['cost'].__setitem__('total_rows',1),
    'wrong_ranking':lambda c:c['plans'][1].__setitem__('order',[7,8,9]),
    'stage_coeff':lambda c:c['stages'][0]['rows'][0]['coeffs'].__setitem__(0,'444'),
    'stage_relation':lambda c:c['stages'][0]['rows'][0].__setitem__('relation','lt'),
    'stage_rule':lambda c:c['stages'][0].__setitem__('rule','MAGIC'),
    'stage_origin':lambda c:c['stages'][0]['rows'][0].__setitem__('origin','FORGED'),
    'fiber_interval':lambda c:c['source']['fiber_intervals'][0].__setitem__(1,'0'),
    'fiber_type':lambda c:c['source'].__setitem__('quantified_axes','FINITE_SAMPLES'),
    'bad_bounding_box':lambda c:c['source']['base_axes'][0].__setitem__(1,'0'),
    'source_bias':lambda c:c['source']['constraints'][0].__setitem__('bias','-30'),
    'source_relation':lambda c:c['source']['constraints'][0].__setitem__('relation','le'),
    'microcell':lambda c:c['source']['microcells'][0].__setitem__('n',55),
    'unknown_claim':lambda c:c.__setitem__('claim','UNKNOWN'),
    'transport':lambda c:c['transport'].__setitem__('added_boundary_witness',True),
    'target_coords':lambda c:c['transport'].__setitem__('target_numeric_coordinates',[0,0]),
    'assurance':lambda c:c.__setitem__('assurance','LEAN_PROVED'),
    'fake_proof':lambda c:c.__setitem__('proof',{'rule':'TRUST_ME'}),
    'wrong_plan_type':lambda c:c['plans'][0].__setitem__('status','EXACTISH'),
}
class M10TamperTests(unittest.TestCase):
    def setUp(self):
        self.good=make('EEE','PROJECT',constraints=OPT3)
        assert accepted(self.good).startswith('ACCEPTED_M10')
    def reject(self,change):
        altered=copy.deepcopy(self.good);change(altered)
        self.assertFalse(verify_m10_certificate(altered).accepted)
for _name,_fn in TAMPERS.items():
    def _factory(mutate):
        def test(self):self.reject(mutate)
        return test
    setattr(M10TamperTests,'test_'+_name,_factory(_fn))

if __name__=='__main__':unittest.main()
