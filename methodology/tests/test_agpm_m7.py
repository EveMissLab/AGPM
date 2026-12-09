"""AGPM-M7 exact continuous REAL interval certificates + adversarial checks.

Tests are bounded evidence, NOT a mathematical completeness proof or RH proof.
"""
from __future__ import annotations
import copy,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m7_continuum import make_m7_certificate
from eml_t2a.agpm.m7_checker import verify_m7_certificate

BASE=((F(1),F(2)),(F(1),F(2)))
MICRO=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
FORM=Band(0,F(0),F(4))
FIBER=(F(0),F(1))

def L(c,b,relation='le'):
    return LinearBound(tuple(F(x) for x in c),F(b),relation)

# For every x in [1,2): x-1 <= y <= x-3/4; y is real in [0,2).
# A global affine selector exists, but CONSTANT-only proposals need depth 2.
PIECE=(L((1,0,-1),-1),L((-1,0,1),F(3,4)))
# y >= x-1 and y < x-1/2 on x in [1,2), y in [0,2).
AFFINE=(L((1,0,-1),-1),L((-1,0,1),F(1,2),'lt'))

def make(mode='ALL_SOME',**kw):
    opts=dict(base_axes=BASE,fiber_interval=FIBER,cells=MICRO,constraints=(),
              mode=mode,depth=2,pi_terms=12)
    opts.update(kw)
    return make_m7_certificate(FORM,**opts)

def expect(c,claim):
    got=verify_m7_certificate(c)
    if not (got.accepted and got.verdict==claim):
        raise AssertionError(f'expected {claim}, got {got}')
    return c

A='ACCEPTED_M7_'
class AGPMM7Test(unittest.TestCase):
    def test_01_all_pair_continuum(self):expect(make('ALL_PAIR'),A+'ALL_BASE_ALL_REAL_FIBER_PROVED')
    def test_02_no_pair_uniform_lt(self):expect(make('NO_PAIR',constraints=(L((0,0,1),0,'lt'),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_03_some_pair_real_rational(self):expect(make('SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(1,3)),A+'EXISTS_REAL_FIBER_PAIR_PROVED')
    def test_04_some_all_continuous(self):expect(make('SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),-1,'lt'),)),A+'EXISTS_BASE_ALL_REAL_FIBER_PROVED')
    def test_05_all_some_affine_selector(self):expect(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=AFFINE),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_06_all_some_constant_split(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=2)
        self.assertEqual(c['proof']['rule'],'SPLIT_SECTION')
        expect(c,A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_07_constant_depth_0_unknown(self):expect(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=0),'UNRESOLVED_ONLY')
    def test_08_two_row_elimination(self):
        cs=(L((0,0,-1),1),L((0,0,1),-1,'lt'))
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=cs)
        self.assertEqual(c['proof']['rule'],'PAIR_ELIMINATION_CONTRADICTION')
        expect(c,A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_09_geometry_empty(self):expect(make('NO_PAIR',base_axes=((F(20),F(21)),(F(0),F(1)))),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_10_strict_upper_limit_unattained(self):
        expect(make('ALL_PAIR',constraints=(L((0,0,1),-1,'lt'),)),A+'ALL_BASE_ALL_REAL_FIBER_PROVED')
    def test_11_strict_upper_attained_at_lower_y_unknown(self):
        expect(make('ALL_PAIR',constraints=(L((0,0,-1),0,'lt'),)),'UNRESOLVED_ONLY')
    def test_12_weak_upper_equal_unattained(self):expect(make('ALL_PAIR',constraints=(L((0,0,1),-1),)),A+'ALL_BASE_ALL_REAL_FIBER_PROVED')
    def test_13_never_strict_lower_attained(self):expect(make('NO_PAIR',constraints=(L((0,0,1),0,'lt'),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_14_never_weak_lower_unattained(self):expect(make('NO_PAIR',constraints=(L((0,0,-1),1),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_15_weak_lower_attained_not_never(self):expect(make('NO_PAIR',constraints=(L((0,0,1),0),)),'UNRESOLVED_ONLY')
    def test_16_someall_strict_at_missing_upper(self):
        expect(make('SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),-1,'lt'),)),A+'EXISTS_BASE_ALL_REAL_FIBER_PROVED')
    def test_17_someall_some_y_fails(self):expect(make('SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),0),)),'UNRESOLVED_ONLY')
    def test_18_point_y_just_below_upper(self):expect(make('SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(999,1000)),A+'EXISTS_REAL_FIBER_PAIR_PROVED')
    def test_19_fiber_upper_endpoint_forbidden(self):
        with self.assertRaises(ValueError):make('SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(1))
    def test_20_point_on_source_upper_endpoint_unknown(self):expect(make('SOME_PAIR',point=(F(2),F(3,2)),fiber_point=F(1,2)),'UNRESOLVED_ONLY')
    def test_21_high_dim_all_pair(self):
        b=BASE+((F(0),F(1)),(F(-1),F(1)))
        expect(make('ALL_PAIR',base_axes=b,constraints=(L((0,0,1,1,0),-3),)),A+'ALL_BASE_ALL_REAL_FIBER_PROVED')
    def test_22_high_dim_all_some(self):
        b=BASE+((F(0),F(1)),)
        cs=(L((0,0,0,-1),0),L((0,0,0,1),-1,'lt'))
        expect(make('ALL_SOME',base_axes=b,constraints=cs),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_23_high_dim_some_all(self):
        b=BASE+((F(0),F(1)),)*3
        expect(make('SOME_ALL',base_axes=b,point=(F(3,2),F(3,2),F(1,2),F(1,2),F(1,2)),
                    constraints=(L((0,0,0,0,0,1),-1,'lt'),)),A+'EXISTS_BASE_ALL_REAL_FIBER_PROVED')
    def test_24_wrong_affine_dimension(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',constraints=(L((1,0),0),))
    def test_25_float_for_fiber_rejected(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',fiber_interval=(F(0),1.0))
    def test_26_float_for_source_rejected(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',base_axes=((1.0,F(2)),BASE[1]))
    def test_27_empty_continuum_rejected(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',fiber_interval=(F(1),F(1)))
    def test_28_reversed_continuum_rejected(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',fiber_interval=(F(2),F(1)))
    def test_29_source_dim_budget(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',base_axes=(BASE[0],)*6)
    def test_30_search_depth_budget(self):
        with self.assertRaises(ValueError):make('ALL_SOME',depth=4)
    def test_31_unknown_mode(self):
        with self.assertRaises(ValueError):make('DREAM_MODE')
    def test_32_missing_exisential_source_point(self):
        with self.assertRaises(ValueError):make('SOME_PAIR',fiber_point=F(1,2))
    def test_33_unexpected_fiber_witness(self):
        with self.assertRaises(ValueError):make('ALL_PAIR',fiber_point=F(1,2))
    def test_34_all_pair_xy_strict_halfopen_both_endpoints(self):
        # x<2, y<1 -> x+y<3, although supremum 3 is not attained.
        expect(make('ALL_PAIR',constraints=(L((1,0,1),-3,'lt'),)),A+'ALL_BASE_ALL_REAL_FIBER_PROVED')
    def test_35_incomplete_pairwise_conjunction_not_overclaimed(self):
        # Both inequalities individually feasible, but no same (x,y).
        # The limited two-row eliminator will close this specific case.
        expect(make('NO_PAIR',constraints=(L((0,0,-1),F(3,4)),L((0,0,1),-F(3,4),'lt'))),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_36_feasible_interval_is_not_all_pair(self):
        expect(make('ALL_PAIR',constraints=(L((0,0,1),-F(1,2)),)),'UNRESOLVED_ONLY')
    def test_37_source_formula_excludes_source_allpair_unknown(self):
        expect(make('ALL_PAIR',base_axes=((F(-1),F(1)),BASE[1])),'UNRESOLVED_ONLY')
    def test_38_source_geometry_only_no_pair(self):
        expect(make('NO_PAIR',base_axes=((F(30),F(31)),BASE[1])),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_39_false_overlap_two_geometry_conditions_not_direct_witness(self):
        expect(make('SOME_PAIR',point=(F(3),F(3)),fiber_point=F(1,2)),'UNRESOLVED_ONLY')
    def test_40_unknown_never_has_a_proof(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=0)
        self.assertIsNone(c['proof']);self.assertIsNone(c['witness'])
    def _mutate(self,cert,fun):
        c=copy.deepcopy(cert);fun(c)
        result=verify_m7_certificate(c)
        self.assertFalse(result.accepted,repr(result))
    def test_41_corrupt_schema(self):self._mutate(make('ALL_PAIR'),lambda x:x.__setitem__('schema','m6'))
    def test_42_corrupt_continuous_flag(self):self._mutate(make('ALL_PAIR'),lambda x:x.__setitem__('continuous_fiber',False))
    def test_43_corrupt_fiber_type(self):self._mutate(make('ALL_PAIR'),lambda x:x['source'].__setitem__('quantified_axis','LAST_AXIS_EXPLICIT_FINITE_SET'))
    def test_44_corrupt_additional_field(self):self._mutate(make('ALL_PAIR'),lambda x:x.__setitem__('global_rh',True))
    def test_45_corrupt_unsupported_transport_numeric(self):self._mutate(make('ALL_PAIR'),lambda x:x['transport'].__setitem__('numeric_target_coordinates',[0,1]))
    def test_46_corrupt_native_inner_index(self):self._mutate(make('ALL_PAIR'),lambda x:x['transport'].__setitem__('native_inner_micro_index',0))
    def test_47_corrupt_boundary_witness(self):self._mutate(make('ALL_PAIR'),lambda x:x['transport'].__setitem__('added_boundary_witness',True))
    def test_48_corrupt_unbounded_claim(self):self._mutate(make('ALL_PAIR'),lambda x:x['transport'].__setitem__('unbounded_fiber_claim',True))
    def test_49_corrupt_rh_claim(self):self._mutate(make('ALL_PAIR'),lambda x:x['transport'].__setitem__('rh_claim',True))
    def test_50_fiber_closed_endpoint_injected(self):
        self._mutate(make('ALL_PAIR',constraints=(L((0,0,1),-1,'lt'),)),lambda x:x['source']['fiber_interval'].__setitem__(1,'2'))
    def test_51_inject_false_constraint_into_allpair(self):
        self._mutate(make('ALL_PAIR'),lambda x:x['source']['constraints'].append(L((0,0,1),0,'lt').record()))
    def test_52_inject_forged_witness(self):self._mutate(make('ALL_PAIR'),lambda x:x.__setitem__('witness',{'fake':'a'}))
    def test_53_inject_fake_unknown_proof(self):
        self._mutate(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=0),
                     lambda x:x.__setitem__('proof',{'rule':'AFFINE_SECTION'}))
    def test_54_corrupt_m5_geometry_proof(self):self._mutate(make('ALL_PAIR'),lambda x:x['proof']['m5'].__setitem__('claim','UNKNOWN'))
    def test_55_corrupt_m5_source_box(self):self._mutate(make('ALL_PAIR'),lambda x:x['proof']['m5']['source']['axes'][0].__setitem__(0,'0'))
    def test_56_bad_real_pair_witness_y(self):
        self._mutate(make('SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(1,2)),lambda x:x['witness'].__setitem__('fiber','1'))
    def test_57_bad_real_pair_witness_x(self):
        self._mutate(make('SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(1,2)),lambda x:x['witness']['base_point'].__setitem__(0,'2'))
    def test_58_bad_someall_partial_y(self):
        self._mutate(make('SOME_ALL',point=(F(3,2),F(3,2))),
                     lambda x:x['source']['constraints'].append(L((0,0,1),-F(1,2)).record()))
    def test_59_bad_section_fiber_endpoint(self):
        self._mutate(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=AFFINE),
                     lambda x:x['proof']['selector'].__setitem__('bias','2'))
    def test_60_bad_section_slope(self):
        self._mutate(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=AFFINE),
                     lambda x:x['proof']['selector'].__setitem__('coeffs',['0','0']))
    def test_61_tamper_split_cut(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=2)
        self._mutate(c,lambda x:x['proof'].__setitem__('cut','7/4'))
    def test_62_tamper_split_child(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=2)
        self._mutate(c,lambda x:x['proof']['left'].__setitem__('rule','GEOMETRY_ONLY'))
    def test_63_tamper_real_interval(self):
        self._mutate(make('ALL_PAIR',constraints=(L((0,0,1),-1,'lt'),)),lambda x:x['source']['fiber_interval'].__setitem__(1,'3'))
    def test_64_tamper_elimination_index(self):
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=(L((0,0,-1),1),L((0,0,1),-1,'lt')))
        self._mutate(c,lambda x:x['proof'].__setitem__('right_index',0))
    def test_65_tamper_elimination_constraints(self):
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=(L((0,0,-1),1),L((0,0,1),-1,'lt')))
        self._mutate(c,lambda x:x['source']['constraints'][1].__setitem__('bias','-2'))
    def test_66_aleatory_rational_source_points_under_selector(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=AFFINE)
        expect(c,A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
        def section(node,p):
            if node['rule']=='AFFINE_SECTION':
                return F(node['selector']['bias'])+sum((F(a)*x for a,x in zip(node['selector']['coeffs'],p)),F(0))
            axis=node['axis'];return section(node['left'] if p[axis]<F(node['cut']) else node['right'],p)
        rng=random.Random(20261111)
        for _ in range(350):
            p=(F(1)+F(rng.randrange(0,4096),4096),F(1)+F(rng.randrange(0,4096),4096))
            y=section(c['proof'],p)
            self.assertTrue(0<=y<2)
            self.assertTrue(all((v.bias+sum((a*t for a,t in zip(v.coeffs,p+(y,))),F(0))<0
                  if v.relation=='lt' else v.bias+sum((a*t for a,t in zip(v.coeffs,p+(y,))),F(0))<=0) for v in AFFINE))
    def test_67_random_const_split_sampling(self):
        c=make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=PIECE,selector_policy='CONSTANT',depth=2)
        expect(c,A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
        def choose(node,x):
            if node['rule']=='AFFINE_SECTION':return F(node['selector']['bias'])
            return choose(node['left'] if x<F(node['cut']) else node['right'],x)
        for i in range(1024):
            x=F(1)+F(i,1024);y=choose(c['proof'],x)
            self.assertTrue(0<=y<2 and x-1<=y<=x-F(3,4))
    def test_68_unavailable_full_reals_quantifier_elimination(self):
        # 2-variable nonlinear or nonrational coefficient syntax is deliberately unsupported.
        with self.assertRaises(ValueError):make('ALL_PAIR',constraints=(L((0,1,1),0),),fiber_interval=(F(0),F(0)))

if __name__=='__main__':unittest.main()
