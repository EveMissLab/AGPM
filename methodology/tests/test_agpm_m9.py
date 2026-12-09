"""AGPM-M9 exact two-fiber mixed-prefix tests (finite software checks).

Tests DO NOT purport to be a proof of general quantifier elimination.
"""
from __future__ import annotations
import copy,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m9_mixed import make_m9_certificate
from eml_t2a.agpm.m9_checker import verify_m9_certificate

BOX=((F(1),F(2)),(F(1),F(2)))
FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
IV=(F(0),F(1))


def L(cs,bias=0,rel='le'):
    return LinearBound(tuple(F(t) for t in cs),F(bias),rel)


def make(prefix='EE',mode='PROJECT',**kw):
    opts=dict(base_axes=BOX,fiber_y=IV,fiber_z=IV,cells=CELL,
              prefix=prefix,mode=mode,pi_terms=12,depth=1)
    opts.update(kw)
    return make_m9_certificate(FORM,**opts)


def accepted(cert):
    v=verify_m9_certificate(cert)
    if not v.accepted:raise AssertionError(str(v))
    return v.verdict


def proof(cert):return cert['claim']!='UNKNOWN'

Y_LT_Z=(L((0,0,1,-1),0,'lt'),)
Y_LE_Z=(L((0,0,1,-1)),)
Y_EQ_Z=(L((0,0,1,-1)),L((0,0,-1,1)))
Z_LE_Y=(L((0,0,-1,1)),)
Z_BOUNDS=(L((0,0,0,-1),F(1,2)), L((0,0,0,1),-F(1,2)))

class M9ExactTests(unittest.TestCase):
    def test_01_prefix_four_distinct(self):
        self.assertEqual({k:proof(make(k,'ALL_BASE',constraints=Y_LT_Z))
                          for k in ('EE','EA','AE','AA')},
                         {'EE':True,'EA':False,'AE':True,'AA':False})
    def test_02_y_equal_z_quantifier_order(self):
        self.assertEqual([proof(make(k,'ALL_BASE',constraints=Y_EQ_Z))
                          for k in ('EE','EA','AE','AA')],[True,False,True,False])
    def test_03_y_le_z_lower_included(self):
        self.assertTrue(proof(make('EA','ALL_BASE',constraints=Y_LE_Z)))
    def test_04_forall_upper_open_strict(self):
        self.assertTrue(proof(make('AA','ALL_BASE',constraints=(L((0,0,0,1),-1,'lt'),))))
    def test_05_forall_lower_included_strict_fails(self):
        self.assertTrue(proof(make('AA','NO_BASE',constraints=(L((0,0,0,-1),0,'lt'),))))
        self.assertFalse(proof(make('AA','ALL_BASE',constraints=(L((0,0,0,-1),0,'lt'),))))
    def test_06_missing_upper_no_exists(self):
        self.assertTrue(proof(make('EE','NO_BASE',constraints=(L((0,0,0,-1),1),))))
    def test_07_missing_upper_all_false(self):
        self.assertTrue(proof(make('AA','NO_BASE',constraints=(L((0,0,0,-1),1),))))
    def test_08_nondegenerate_closed_midpoint(self):
        self.assertTrue(proof(make('EE','ALL_BASE',constraints=Z_BOUNDS)))
    def test_09_strict_midpoint_no_exists(self):
        row=Z_BOUNDS+(L((0,0,0,1),-F(1,2),'lt'),)
        self.assertTrue(proof(make('EE','NO_BASE',constraints=row)))
    def test_10_mixed_prefix_all_projection_proved(self):
        for prefix in ('EE','EA','AE','AA'):
            self.assertTrue(proof(make(prefix,'PROJECT',constraints=Y_LT_Z)))
    def test_11_same_source_witness(self):
        c=make('AE','SOURCE_POINT',constraints=Y_LT_Z,
               base_point=(F(3,2),F(3,2)))
        self.assertTrue(proof(c));self.assertIn('ACCEPTED_M9_',accepted(c))
    def test_12_full_explicit_real_witness(self):
        c=make('EE','EXPLICIT_TRIPLE',constraints=Y_LT_Z,
               base_point=(F(3,2),F(3,2)),y=F(1,4),z=F(3,4))
        self.assertTrue(proof(c));accepted(c)
    def test_13_wrong_explicit_real_witness_unknown(self):
        c=make('EE','EXPLICIT_TRIPLE',constraints=Y_LT_Z,
               base_point=(F(3,2),F(3,2)),y=F(3,4),z=F(1,4))
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_14_wrong_source_witness_unknown(self):
        c=make('AE','SOURCE_POINT',base_point=(F(0),F(0)))
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_15_no_source_geometry(self):
        c=make('EE','NO_BASE',base_axes=((F(20),F(21)),BOX[1]))
        self.assertTrue(proof(c));accepted(c)
    def test_16_projection_still_exact_if_geom_unknown(self):
        c=make('AE','PROJECT',base_axes=((F(-1),F(1)),BOX[1]))
        self.assertTrue(proof(c));accepted(c)
    def test_17_geometry_full_unknown_is_not_proof(self):
        c=make('AE','ALL_BASE',base_axes=((F(-1),F(1)),BOX[1]))
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_18_high_dim_4_base(self):
        cs=(L((0,0,0,0,1,-1),0,'lt'),)
        c=make('AE','ALL_BASE',base_axes=BOX+(IV,IV),constraints=cs)
        self.assertTrue(proof(c));accepted(c)
    def test_19_source_only_affine_row(self):
        c=make('AA','ALL_BASE',constraints=(L((1,0,0,0),-2,'lt'),))
        self.assertTrue(proof(c));accepted(c)
    def test_20_source_only_false(self):
        c=make('EE','NO_BASE',constraints=(L((0,0,0,0),0,'lt'),))
        self.assertTrue(proof(c));accepted(c)
    def test_21_nonuniform_source_fiber_separation(self):
        cs=(L((1,0,-1,0),-1),L((-1,0,1,0),1,'lt'))
        c=make('EE','NO_BASE',fiber_y=(F(0),F(2)),constraints=cs)
        self.assertTrue(proof(c));accepted(c)
    def test_22_quantifier_prefix_marker(self):
        for p in ('EE','EA','AE','AA'):
            c=make(p,'PROJECT')
            self.assertEqual(c['reduction']['stage1_rule'],
                             'FM_EXISTS_Z' if p[1]=='E' else 'ENDPOINT_FORALL_Z')
            self.assertEqual(c['reduction']['stage2_rule'],
                             'FM_EXISTS_Y' if p[0]=='E' else 'ENDPOINT_FORALL_Y')
    def test_23_unknown_no_proof_no_witness(self):
        c=make('EE','NO_BASE',constraints=Y_LT_Z)
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
        self.assertIsNone(c['proof']);self.assertIsNone(c['witness'])
    def test_24_halfopen_upper_base_rejected_as_witness(self):
        c=make('EE','SOURCE_POINT',base_point=(F(2),F(3,2)))
        self.assertEqual(accepted(c),'UNRESOLVED_ONLY')
    def test_25_empty_conditions_four_prefixes(self):
        for p in ('EE','EA','AE','AA'):
            self.assertTrue(proof(make(p,'ALL_BASE')))
    def test_26_y_z_shared_constraints_negative(self):
        cs=(L((0,0,1,-1),0,'lt'),L((0,0,-1,1),0,'lt'))
        self.assertTrue(proof(make('EE','NO_BASE',constraints=cs)))
    def test_27_fm_origin_is_reconstructed(self):
        c=make('EE','PROJECT',constraints=Y_EQ_Z)
        self.assertTrue(any('lower' in r['origin'] for r in c['reduction']['stage1']))
        self.assertTrue(any('lower' in r['origin'] for r in c['reduction']['stage2']))
        accepted(c)
    def test_28_no_partial_false_to_global_without_split(self):
        cs=(L((1,0,0,0),-F(3,2)),)
        self.assertEqual(accepted(make('EE','NO_BASE',constraints=cs,depth=0)),
                         'UNRESOLVED_ONLY')
    def test_29_piecewise_search_no_uses_two_reasons(self):
        cs=(L((1,0,-1,0),-1),L((-1,0,-1,0),2),L((0,0,1,0),-F(1,2),'lt'))
        c=make('EE','NO_BASE',fiber_y=(F(0),F(2)),constraints=cs,depth=1)
        self.assertEqual(c['proof']['rule'],'SOURCE_SPLIT_NO')
        accepted(c)
    def test_30_same_conditions_with_depth0_unknown(self):
        cs=(L((1,0,-1,0),-1),L((-1,0,-1,0),2),L((0,0,1,0),-F(1,2),'lt'))
        self.assertEqual(accepted(make('EE','NO_BASE',fiber_y=(F(0),F(2)),
                                       constraints=cs,depth=0)),'UNRESOLVED_ONLY')
    def test_31_noninteger_fiber_domain_endpoints(self):
        c=make('AA','ALL_BASE',fiber_z=(F(1,3),F(2,3)),constraints=(
            L((0,0,0,1),-F(2,3),'lt'),))
        self.assertTrue(proof(c));accepted(c)
    def test_32_strict_constraint_independent_of_fiber(self):
        c=make('AA','NO_BASE',constraints=(L((0,0,0,0),0,'lt'),))
        self.assertTrue(proof(c));accepted(c)
    def test_33_changed_depth_does_not_change_projection(self):
        a=make('EA','PROJECT',constraints=Y_LE_Z,depth=0)
        b=make('EA','PROJECT',constraints=Y_LE_Z,depth=3)
        self.assertEqual(a['reduction'],b['reduction'])
    def test_34_can_prove_nonempty_without_explicit_fiber_witness(self):
        c=make('AE','SOURCE_POINT',constraints=Y_LT_Z,base_point=(F(3,2),F(3,2)))
        self.assertEqual(set(c['witness']),{'base'})
        accepted(c)
    def test_35_raw_formula_still_source_only(self):
        c=make('EE','PROJECT');self.assertIn('formula',c['source']);accepted(c)
    def test_36_source_with_offset_centers_supported(self):
        cells=(PiMicroCell((F(1),F(1)),0,0,0,2,0),)
        c=make('AA','PROJECT',cells=cells);accepted(c)

class M9NegativeTests(unittest.TestCase):
    def test_invalid_float_fiber_y(self):
        with self.assertRaises(ValueError):make(fiber_y=(F(0),1.0))
    def test_invalid_float_fiber_z(self):
        with self.assertRaises(ValueError):make(fiber_z=(F(0),1.0))
    def test_invalid_reversed_y(self):
        with self.assertRaises(ValueError):make(fiber_y=(F(1),F(0)))
    def test_invalid_reversed_z(self):
        with self.assertRaises(ValueError):make(fiber_z=(F(1),F(0)))
    def test_bad_dim_low(self):
        with self.assertRaises(ValueError):make(base_axes=(BOX[0],))
    def test_bad_dim_high(self):
        with self.assertRaises(ValueError):make(base_axes=BOX+IV*3)
    def test_bad_coeff_dim(self):
        with self.assertRaises(ValueError):make(constraints=(L((1,2,3),0),))
    def test_bad_prefix(self):
        with self.assertRaises(ValueError):make(prefix='EX')
    def test_bad_mode(self):
        with self.assertRaises(ValueError):make(mode='RH')
    def test_explicit_trip_requires_ee(self):
        with self.assertRaises(ValueError):make('AE','EXPLICIT_TRIPLE',base_point=(F(3,2),F(3,2)),y=F(0),z=F(0))
    def test_bad_pi_terms(self):
        with self.assertRaises(ValueError):make(pi_terms=0)
    def test_bad_depth(self):
        with self.assertRaises(ValueError):make(depth=4)
    def test_float_base_point(self):
        with self.assertRaises(ValueError):make('EE','SOURCE_POINT',base_point=(1.5,F(3,2)))
    def test_extra_y_for_project(self):
        with self.assertRaises(ValueError):make(y=F(0))
    def test_missing_point_for_source(self):
        with self.assertRaises(ValueError):make('AA','SOURCE_POINT')
    def test_missing_z_for_explicit(self):
        with self.assertRaises(ValueError):make('EE','EXPLICIT_TRIPLE',base_point=(F(3,2),F(3,2)),y=F(0))

class M9TamperTests(unittest.TestCase):
    def setUp(self):
        self.c=make('AE','ALL_BASE',constraints=Y_LT_Z)
        assert accepted(self.c).startswith('ACCEPTED_M9_')
    def reject(self,fn):
        c=copy.deepcopy(self.c);fn(c)
        self.assertFalse(verify_m9_certificate(c).accepted)
    def test_tamper_01_claim(self):self.reject(lambda c:c.__setitem__('claim','RH_PROVED'))
    def test_tamper_02_prefix(self):self.reject(lambda c:c.__setitem__('prefix','EA'))
    def test_tamper_03_bad_scope(self):self.reject(lambda c:c.__setitem__('scope','GLOBAL_RH'))
    def test_tamper_04_extra_field(self):self.reject(lambda c:c.__setitem__('new_axiom',True))
    def test_tamper_05_removed_projection(self):self.reject(lambda c:c['reduction'].__setitem__('stage2',[]))
    def test_tamper_06_changed_stage1(self):self.reject(lambda c:c['reduction']['stage1'][0].__setitem__('bias','123'))
    def test_tamper_07_changed_stage2(self):self.reject(lambda c:c['reduction']['stage2'][0].__setitem__('bias','123'))
    def test_tamper_08_bad_stage_name(self):self.reject(lambda c:c['reduction'].__setitem__('stage2_rule','HALLUCINATION'))
    def test_tamper_09_changed_fiber_y(self):self.reject(lambda c:c['source'].__setitem__('fiber_y',['1','2']))
    def test_tamper_10_changed_fiber_z(self):self.reject(lambda c:c['source'].__setitem__('fiber_z',['1','2']))
    def test_tamper_11_changed_constraint(self):self.reject(lambda c:c['source']['constraints'][0].__setitem__('bias','5'))
    def test_tamper_12_transport(self):self.reject(lambda c:c['transport'].__setitem__('added_boundary_witness',True))
    def test_tamper_13_rh_claim(self):self.reject(lambda c:c['transport'].__setitem__('rh_claim',True))
    def test_tamper_14_fake_m5(self):self.reject(lambda c:c['proof'].__setitem__('m5',{}))
    def test_tamper_15_fake_witness(self):self.reject(lambda c:c.__setitem__('witness',{'base':['1','1']}))
    def test_tamper_16_bad_assurance(self):self.reject(lambda c:c.__setitem__('assurance','LEAN_PROVED'))
    def test_tamper_17_finite_axis(self):self.reject(lambda c:c['source'].__setitem__('quantified_axes','FINITE'))
    def test_tamper_18_bad_formula(self):self.reject(lambda c:c['source'].__setitem__('formula',{}))
    def test_tamper_19_changed_micro(self):self.reject(lambda c:c['source'].__setitem__('microcells',[]))
    def test_tamper_20_bad_depth(self):self.reject(lambda c:c.__setitem__('search_depth',100))

class M9PropertyTests(unittest.TestCase):
    def test_random_two_stage_reduction_self_consistency(self):
        """Independent reduction equality over randomized small rational systems."""
        rng=random.Random(1099)
        for _ in range(160):
            cs=tuple(L((rng.randint(-2,2),rng.randint(-2,2),
                        rng.randint(-2,2),rng.randint(-2,2)),
                        F(rng.randint(-3,3),rng.choice((1,2,3))),
                        rng.choice(('le','lt'))) for j in range(rng.randrange(0,5)))
            p=rng.choice(('EE','EA','AE','AA'))
            c=make(p,'PROJECT',constraints=cs)
            v=verify_m9_certificate(c)
            self.assertTrue(v.accepted,(cs,p,v))
    def test_random_reordered_existential_is_semantically_same(self):
        """Finite source evaluations compare EE under y/z exchange; not a proof."""
        rng=random.Random(237)
        for _ in range(80):
            cs=tuple(L((rng.randint(-2,2),rng.randint(-2,2),
                        rng.randint(-2,2),rng.randint(-2,2)),
                        F(rng.randint(-3,3),2),'lt' if rng.getrandbits(1) else 'le')
                     for i in range(rng.randrange(0,5)))
            a=make('EE','PROJECT',constraints=cs)
            swap=tuple(L(v.coeffs[:2]+(v.coeffs[3],v.coeffs[2]),v.bias,v.relation)
                       for v in cs)
            b=make('EE','PROJECT',constraints=swap)
            for x in (F(1),F(5,4),F(3,2),F(7,4)):
                source=(x,F(3,2))
                def sat(cert):
                    return all((sum((F(q)*v for q,v in zip(r['coeffs'],source)),F(r['bias']))
                                <0 if r['relation']=='lt' else
                                sum((F(q)*v for q,v in zip(r['coeffs'],source)),F(r['bias']))<=0)
                               for r in cert['reduction']['stage2'])
                self.assertEqual(sat(a),sat(b))
    def test_forged_no_base_split_rejected(self):
        c=make('EE','NO_BASE',constraints=Y_LT_Z)
        c['claim']='ALL_BASE_NO_PREFIX_SOLUTION_PROVED'
        c['proof']={'rule':'SOURCE_SPLIT_NO','axis':0,'cut':'3/2','left':
                    {'rule':'PROJECTED_ROW_FALSE','index':0},'right':
                    {'rule':'PROJECTED_ROW_FALSE','index':0}}
        self.assertFalse(verify_m9_certificate(c).accepted)
    def test_wrong_witness_source_rejected(self):
        c=make('EE','EXPLICIT_TRIPLE',constraints=Y_LT_Z,base_point=(F(3,2),F(3,2)),y=F(1,4),z=F(3,4))
        c['witness']['y']='3/4'
        self.assertFalse(verify_m9_certificate(c).accepted)

if __name__=='__main__':unittest.main()
