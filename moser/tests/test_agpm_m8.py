"""M8 strict real-FM projection / universal-existential and nonexistence tests.

All numeric stress tests are finite regression evidence, not Lean proofs.
"""
import copy,random,sys,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m8_elimination import make_m8_certificate
from eml_t2a.agpm.m8_checker import verify_m8_certificate

B=((F(1),F(2)),(F(1),F(2)))
FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
Y=(F(0),F(1))
A='ACCEPTED_M8_'

def L(cs,b,rel='le'):
    return LinearBound(tuple(F(v) for v in cs),F(b),rel)

def make(mode='PROJECT',**kw):
    opt=dict(base_axes=B,fiber_interval=Y,cells=CELL,constraints=(),mode=mode,depth=1,pi_terms=12)
    opt.update(kw)
    return make_m8_certificate(FORM,**opt)

def assert_verdict(c,v):
    got=verify_m8_certificate(c)
    if not got.accepted or got.verdict!=v:raise AssertionError(f'{v}: {got}')
    return c

# Constraints: y >= x-1; y >= 2-x; y < 1/2.
# For x<3/2 the second lower bound conflicts; for x>=3/2 the first.
PIECE=(L((1,0,-1),-1),L((-1,0,-1),2),L((0,0,1),-F(1,2),'lt'))

class AGPMM8Test(unittest.TestCase):
    def test_01_project_empty_conditions(self):assert_verdict(make(),A+'EXACT_FM_PROJECTION_ONLY')
    def test_02_project_constraints_keep_source(self):
        c=make(constraints=(L((1,0,0),-2,'lt'),))
        assert_verdict(c,A+'EXACT_FM_PROJECTION_ONLY')
        self.assertEqual(c['projection'][0]['origin'],{'source':'INPUT_0'})
    def test_03_projection_includes_domain_pair(self):
        c=make();self.assertEqual(len(c['projection']),1);self.assertEqual(c['projection'][0]['relation'],'lt')
    def test_04_upper_open_domain_strict(self):
        c=make(constraints=(L((0,0,-1),1),));self.assertEqual(c['projection'][0]['relation'],'lt')
        assert_verdict(make('NO_PAIR',constraints=(L((0,0,-1),1),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_05_y_strict_below_zero_none(self):assert_verdict(make('NO_PAIR',constraints=(L((0,0,1),0,'lt'),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_06_y_at_closed_lower_endpoint_exists(self):
        assert_verdict(make('ALL_SOME',constraints=(L((0,0,1),0),)),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_07_y_zero_strict_not_exists(self):
        assert_verdict(make('NO_PAIR',constraints=(L((0,0,-1),0,'lt'),L((0,0,1),0))),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_08_equality_closed_zero_valid(self):
        assert_verdict(make('ALL_SOME',constraints=(L((0,0,-1),0),L((0,0,1),0))),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_09_strict_upper_not_attained_lhs(self):
        assert_verdict(make('ALL_SOME',constraints=(L((0,0,1),-1,'lt'),)),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_10_equality_at_excluded_upper_is_empty(self):
        assert_verdict(make('NO_PAIR',constraints=(L((0,0,-1),1),L((0,0,1),-1))),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_11_constant_y_half_still_exists(self):
        cs=(L((0,0,-1),F(1,2)),L((0,0,1),-F(1,2)))
        assert_verdict(make('ALL_SOME',constraints=cs),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_12_constant_y_half_strict_fails(self):
        cs=(L((0,0,-1),F(1,2)),L((0,0,1),-F(1,2),'lt'))
        assert_verdict(make('NO_PAIR',constraints=cs),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_13_x_dependent_real_y_exists(self):
        cs=(L((1,0,-1),-1),L((-1,0,1),F(1,2),'lt'))
        assert_verdict(make('ALL_SOME',fiber_interval=(F(0),F(2)),constraints=cs),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_14_x_dependent_real_y_inconsistent(self):
        cs=(L((1,0,-1),-1),L((-1,0,1),1,'lt'))
        assert_verdict(make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=cs),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_15_piecewise_multiple_conflicts(self):
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE,depth=1)
        self.assertEqual(c['proof']['rule'],'FM_SPLIT_NO_PAIR')
        assert_verdict(c,A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_16_piecewise_without_split_unknown(self):
        assert_verdict(make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE,depth=0),'UNRESOLVED_ONLY')
    def test_17_source_geometry_empty_no_pair(self):
        c=make('NO_PAIR',base_axes=((F(20),F(21)),B[1]))
        assert_verdict(c,A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_18_source_geometry_unknown_all_some(self):
        assert_verdict(make('ALL_SOME',base_axes=((F(-1),F(1)),B[1])),'UNRESOLVED_ONLY')
    def test_19_source_formula_false_no_pair(self):
        c=make('NO_PAIR',base_axes=((F(-2),F(-1)),B[1]))
        assert_verdict(c,A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_20_source_only_row_full(self):
        assert_verdict(make('ALL_SOME',constraints=(L((1,0,0),-2,'lt'),)),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_21_source_only_row_zero_strict_no_pair(self):
        assert_verdict(make('NO_PAIR',constraints=(L((0,0,0),0,'lt'),)),A+'ALL_BASE_NO_REAL_FIBER_PROVED')
    def test_22_source_only_row_partial_unknown(self):
        assert_verdict(make('ALL_SOME',constraints=(L((1,0,0),-F(3,2)),)),'UNRESOLVED_ONLY')
    def test_23_project_still_valid_with_source_unknown(self):
        assert_verdict(make('PROJECT',base_axes=((F(-1),F(1)),B[1])),A+'EXACT_FM_PROJECTION_ONLY')
    def test_24_source_dimension_3(self):
        b=B+((F(0),F(1)),)
        cs=(L((0,0,1,-1),-1),L((0,0,-1,1),-F(1,2),'lt'))
        assert_verdict(make('ALL_SOME',base_axes=b,fiber_interval=(F(0),F(2)),constraints=cs),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_25_source_dimension_5(self):
        b=B+((F(0),F(1)),(F(0),F(1)),(F(0),F(1)))
        assert_verdict(make('ALL_SOME',base_axes=b,constraints=(L((0,0,0,0,0,1),-1,'lt'),)),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_26_two_independent_source_rows(self):
        cs=(L((1,0,0),-2,'lt'),L((0,1,0),-2,'lt'))
        c=make('ALL_SOME',constraints=cs)
        self.assertEqual(len(c['projection']),3)
        assert_verdict(c,A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_27_more_lower_upper_cross_pairs(self):
        cs=(L((1,0,-1),-1),L((0,1,-1),-1),L((-1,-1,1),F(1,2)))
        c=make('PROJECT',constraints=cs)
        self.assertEqual(len(c['projection']),6) # (2+1) lowers * (1+1) uppers
        assert_verdict(c,A+'EXACT_FM_PROJECTION_ONLY')
    def test_28_positive_and_negative_y_coefficients(self):
        cs=(L((0,0,-2),1),L((0,0,3),-2))
        assert_verdict(make('ALL_SOME',constraints=cs),A+'ALL_BASE_SOME_REAL_FIBER_PROVED')
    def test_29_y_zero_pair_nonstrict(self):
        cs=(L((0,0,-1),0),L((0,0,1),0))
        c=make('PROJECT',constraints=cs)
        pairs=[p for p in c['projection'] if p['origin']=={'lower':'INPUT_0','upper':'INPUT_1'}]
        self.assertEqual(pairs[0]['relation'],'le')
    def test_30_y_zero_pair_strict(self):
        cs=(L((0,0,-1),0,'lt'),L((0,0,1),0))
        c=make('PROJECT',constraints=cs)
        pairs=[p for p in c['projection'] if p['origin']=={'lower':'INPUT_0','upper':'INPUT_1'}]
        self.assertEqual(pairs[0]['relation'],'lt')
    def test_31_no_claim_about_all_y(self):
        c=make('ALL_SOME');self.assertNotIn('ALL_REAL_FIBER_PROVED',c['claim'])
    def test_32_projection_carries_provenance(self):
        c=make('PROJECT',constraints=(L((0,0,-1),0),L((0,0,1),-F(1,2))))
        self.assertTrue(all('origin' in p for p in c['projection']))
    def test_33_all_some_unknown_has_no_proof(self):
        c=make('ALL_SOME',constraints=(L((0,0,1),0,'lt'),))
        self.assertIsNone(c['proof']);self.assertEqual(c['claim'],'UNKNOWN')
    def test_34_invalid_float_in_base_rejected(self):
        with self.assertRaises(ValueError):make(base_axes=((F(1),2.0),B[1]))
    def test_35_invalid_float_fiber_rejected(self):
        with self.assertRaises(ValueError):make(fiber_interval=(F(0),1.0))
    def test_36_inverted_fiber_rejected(self):
        with self.assertRaises(ValueError):make(fiber_interval=(F(2),F(1)))
    def test_37_malformed_constraint_arity(self):
        with self.assertRaises(ValueError):make(constraints=(L((0,0),0),))
    def test_38_invalid_depth(self):
        with self.assertRaises(ValueError):make(depth=4)
    def test_39_invalid_mode(self):
        with self.assertRaises(ValueError):make(mode='UNBOUNDED')
    def test_40_wrong_base_dimension(self):
        with self.assertRaises(ValueError):make(base_axes=(B[0],))
    def test_41_wrong_pi_precision(self):
        with self.assertRaises(ValueError):make(pi_terms=0)
    def test_42_reject_discrete_fiber_retyping(self):
        c=make();c['source']['quantified_axis']='EXPLICIT_FINITE_SET'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_43_reject_fake_rh_field(self):
        c=make();c['rh_proved']=True
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_44_reject_modified_projection_coefficient(self):
        c=make('ALL_SOME');c['projection'][0]['bias']='1'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_45_reject_omitted_projection_row(self):
        c=make('PROJECT');c['projection']=[]
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_46_reject_fake_origin(self):
        c=make('PROJECT');c['projection'][0]['origin']['lower']='INPUT_0'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_47_reject_relaxation_of_strict(self):
        c=make('PROJECT');c['projection'][0]['relation']='le'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_48_reject_forged_all_some_from_false(self):
        c=make('ALL_SOME',constraints=(L((0,0,1),0,'lt'),))
        c['claim']='ALL_BASE_SOME_REAL_FIBER_PROVED';c['proof']={'rule':'FM_ALL_SOURCE_EXISTS_FIBER','m5':{}}
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_49_reject_fake_exclusion_leaf(self):
        c=make('NO_PAIR',constraints=(L((0,0,-1),1),))
        c['proof']['row_index']=0 # likely first row is false? try unrelated
        c['proof']['row_index']=1000
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_50_reject_forged_split(self):
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE)
        c['proof']['cut']='5/2'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_51_reject_missing_right_split(self):
        c=make('NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE)
        del c['proof']['right']
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_52_reject_excess_depth_by_schema(self):
        c=make('NO_PAIR');c['search_depth']=100
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_53_reject_m5_forged_claim(self):
        c=make('ALL_SOME');c['proof']['m5']['claim']='EMPTY_PROVED'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_54_reject_added_boundary_witness(self):
        c=make();c['transport']['added_boundary_witness']=True
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_55_reject_native_inner_micro_index(self):
        c=make();c['transport']['native_inner_micro_index']=3
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_56_reject_numeric_target_coordinates(self):
        c=make();c['transport']['numeric_target_coordinates']=[1.0,2.0]
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_57_reject_fake_mechanical_formalization(self):
        c=make();c['assurance']='LEAN_CERTIFIED'
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_58_reject_unknown_with_fake_proof(self):
        c=make('ALL_SOME',constraints=(L((0,0,1),0,'lt'),))
        c['proof']={'rule':'MAGIC'}
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_59_reject_changed_source_constraint_without_projection_update(self):
        c=make('ALL_SOME');c['source']['constraints'].append(L((0,0,1),0,'lt').record())
        self.assertFalse(verify_m8_certificate(c).accepted)
    def test_60_reject_source_box_change_without_m5_update(self):
        c=make('ALL_SOME');c['source']['base_axes'][0][0]='-2'
        self.assertFalse(verify_m8_certificate(c).accepted)

    def test_61_sample_semantics_strict_real_not_just_points(self):
        # Random finite rational probes of independently reconstructed feasible
        # intervals; this is a regression, not a soundness proof.
        rng=random.Random(20261111)
        for _ in range(350):
            cs=[]
            for __ in range(rng.randrange(5)):
                a,b,c=[F(rng.randrange(-3,4),rng.randrange(1,4)) for k in range(3)]
                bias=F(rng.randrange(-4,5),rng.randrange(1,4))
                cs.append(LinearBound((a,b,c),bias,rng.choice(('lt','le'))))
            cert=make('PROJECT',constraints=tuple(cs))
            self.assertTrue(verify_m8_certificate(cert).accepted)
            for __ in range(4):
                x=(F(1)+F(rng.randrange(0,16),16),F(1)+F(rng.randrange(0,16),16))
                Lows=[(Y[0],False)];Ups=[(Y[1],True)];flat_ok=True
                for row in cs:
                    w=row.coeffs[2]
                    z=row.bias+row.coeffs[0]*x[0]+row.coeffs[1]*x[1]
                    if w==0:
                        flat_ok &= (z<0 if row.relation=='lt' else z<=0)
                    elif w>0:Ups.append((-z/w,row.relation=='lt'))
                    else:Lows.append((-z/w,row.relation=='lt'))
                Lmax=max(z for z,_ in Lows);Umin=min(z for z,_ in Ups)
                low_strict=any(t for z,t in Lows if z==Lmax)
                up_strict=any(t for z,t in Ups if z==Umin)
                actual=flat_ok and (Lmax<Umin or (Lmax==Umin and not low_strict and not up_strict))
                projected=all((sum((F(v)*p for v,p in zip(row['coeffs'],x)),F(row['bias']))<0
                              if row['relation']=='lt' else
                              sum((F(v)*p for v,p in zip(row['coeffs'],x)),F(row['bias']))<=0)
                              for row in cert['projection'])
                self.assertEqual(actual,projected)

if __name__=='__main__':unittest.main()
