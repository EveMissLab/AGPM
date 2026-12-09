"""Finite M5 producer/checker tests; not a general proof theorem."""
from __future__ import annotations
import copy
import random
import sys
import unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell,CenterPoint
from eml_t2a.agpm.m5_search import LinearBound,make_m5_certificate
from eml_t2a.agpm.m5_checker import verify_m5_certificate

Z=(F(0),F(0))
def c(center=Z,q=2,l=0): return PiMicroCell(center,0,0,0,q,l)
def A(*b): return tuple(tuple(F(a) for a in segment) for segment in b)
def L(coeffs,bias,rel='lt'): return LinearBound(tuple(F(x) for x in coeffs),F(bias),rel)

def mk(axes=None,cells=None,linear=(),mode='EMPTY',depth=0,witness=None,formula=None):
    if axes is None: axes=A((1,2),(1,2),(0,1))
    if cells is None: cells=(c(),)
    if formula is None: formula=Band(0,F(0),F(4))
    return make_m5_certificate(formula,axes=axes,cells=cells,
                               constraints=linear,mode=mode,depth=depth,witness=witness)

def checked(cert,expected):
    v=verify_m5_certificate(cert)
    if not v.accepted or v.verdict!=expected:
        raise AssertionError(f'{v}: expected {expected}')
    return cert

class AGPMM5Test(unittest.TestCase):
    def test_01_linear_strict_lower_equal_zero_empty(self):
        checked(mk(linear=(L((0,0,1),0),)),'ACCEPTED_M5_EMPTY_PROVED')
    def test_02_linear_nonstrict_lower_equal_zero_not_empty(self):
        out=mk(linear=(L((0,0,1),0,'le'),))
        self.assertEqual(out['claim'],'UNKNOWN');checked(out,'UNRESOLVED_ONLY')
    def test_03_linear_nonstrict_lower_positive_empty(self):
        checked(mk(linear=(L((0,0,1),1,'le'),)),'ACCEPTED_M5_EMPTY_PROVED')
    def test_04_linear_sign_negative(self):
        checked(mk(linear=(L((0,0,-1),F(2)),)),'ACCEPTED_M5_EMPTY_PROVED')
    def test_05_m4_projected_empty(self):
        checked(mk(axes=A((20,21),(0,1),(0,1))),'ACCEPTED_M5_EMPTY_PROVED')
    def test_06_mixed_geom_affine_split(self):
        out=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
               linear=(L((1,0,0),-2),),depth=1)
        self.assertEqual(out['proof']['rule'],'SPLIT_EMPTY')
        self.assertEqual(out['proof']['axis'],0)
        checked(out,'ACCEPTED_M5_EMPTY_PROVED')
    def test_07_depth_zero_remains_unknown(self):
        out=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
               linear=(L((1,0,0),-2),),depth=0)
        self.assertEqual(out['claim'],'UNKNOWN');checked(out,'UNRESOLVED_ONLY')
    def test_08_highdim_contradiction_split(self):
        checked(mk(linear=(L((0,0,1),F(-1,2)),L((0,0,-1),F(1,2))),depth=1),
                'ACCEPTED_M5_EMPTY_PROVED')
    def test_09_highdim_six_axes(self):
        checked(mk(axes=A((1,2),(1,2),(0,1),(0,1),(0,1),(0,1)),
                   linear=(L((0,0,0,0,0,1),0),)),'ACCEPTED_M5_EMPTY_PROVED')
    def test_10_full_well_inside(self):
        checked(mk(mode='FULL',linear=(L((0,0,1),-2),)),'ACCEPTED_M5_FULL_PROVED')
    def test_11_full_boundary_unknown(self):
        x=mk(mode='FULL',linear=(L((0,0,1),F(-1,2)),))
        self.assertEqual(x['claim'],'UNKNOWN');checked(x,'UNRESOLVED_ONLY')
    def test_12_full_with_no_highdim_constraint(self):
        checked(mk(mode='FULL',linear=()),'ACCEPTED_M5_FULL_PROVED')
    def test_13_witness(self):
        checked(mk(mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4)),
                   linear=(L((0,0,1),F(-1,2)),)),'ACCEPTED_M5_WITNESS_PROVED')
    def test_14_highdim_witness_fails_additional(self):
        x=mk(mode='WITNESS',witness=(F(3,2),F(3,2),F(3,4)),
             linear=(L((0,0,1),F(-1,2)),))
        self.assertEqual(x['claim'],'UNKNOWN');checked(x,'UNRESOLVED_ONLY')
    def test_15_point_on_excluded_upper_boundary(self):
        x=mk(mode='WITNESS',witness=(F(2),F(3,2),F(1,4)))
        self.assertEqual(x['claim'],'UNKNOWN')
    def test_16_point_projection_not_in_micro(self):
        x=mk(mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4)),cells=(c((F(20),F(0))),))
        self.assertEqual(x['claim'],'UNKNOWN')
    def test_17_all_dimensions_full(self):
        checked(mk(axes=A((1,2),(1,2),(0,1),(0,1)),mode='FULL',
                   linear=(L((0,0,1,1),-3),)),'ACCEPTED_M5_FULL_PROVED')
    def test_18_all_dimensions_witness(self):
        checked(mk(axes=A((1,2),(1,2),(0,1),(0,1)),mode='WITNESS',
                   witness=(F(3,2),F(3,2),F(1,4),F(1,4)),
                   linear=(L((0,0,1,1),-1),)),'ACCEPTED_M5_WITNESS_PROVED')
    def test_19_noncenter_reject_center_witness(self):
        x=mk(axes=A((-1,1),(-1,1),(0,1)),mode='WITNESS',witness=(F(0),F(0),F(1,2)))
        self.assertEqual(x['claim'],'UNKNOWN')
    def test_20_center_point_as_micro(self):
        checked(mk(axes=A((-1,1),(-1,1),(0,1)),cells=(CenterPoint(Z),),
                   formula=Band(0,F(-1),F(1)),mode='WITNESS',
                   witness=(F(0),F(0),F(1,2))), 'ACCEPTED_M5_WITNESS_PROVED')
    def test_21_float_rejected(self):
        with self.assertRaises(ValueError):mk(axes=((0.0,F(1)),(F(0),F(1))))
    def test_22_dimension_seven_rejected(self):
        with self.assertRaises(ValueError):mk(axes=A(*([(0,1)]*7)))
    def test_23_bad_linear_dimension_rejected(self):
        with self.assertRaises(ValueError):mk(linear=(L((1,0),1),))
    def test_24_invalid_mode_rejected(self):
        with self.assertRaises(ValueError):mk(mode='ASSERT')
    def test_25_depth_over_three_rejected(self):
        with self.assertRaises(ValueError):mk(depth=4)
    def test_26_noncano_fraction_rejected(self):
        x=mk(linear=(L((0,0,1),0),))
        x['source']['axes'][0][0]='01'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_27_mutate_claim_unknown_into_proved(self):
        x=mk(linear=(L((0,0,1),0,'le'),))
        x['claim']='EMPTY_PROVED'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_28_mutate_linear_source_on_empty(self):
        x=mk(linear=(L((0,0,1),0),))
        x['source']['constraints'][0]['bias']='-1'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_29_mutate_linear_rule_index(self):
        x=mk(linear=(L((0,0,1),0),))
        x['proof']['index']=100
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_30_mutate_split_cut(self):
        x=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
             linear=(L((1,0,0),-2),),depth=1)
        x['proof']['cut']='1'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_31_mutate_split_axis(self):
        x=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
             linear=(L((1,0,0),-2),),depth=1)
        x['proof']['axis']=2
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_32_mutate_split_child_leaf(self):
        x=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
             linear=(L((1,0,0),-2),),depth=1)
        x['proof']['left']={'rule':'LINEAR_EMPTY','index':0}
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_33_mutate_m4_source_projection(self):
        x=mk(mode='FULL')
        x['proof']['m4']['source']['grid']['step'][0]='2'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_34_mutate_m4_claim(self):
        x=mk(mode='FULL')
        x['proof']['m4']['claim']='WITNESS_PROVED'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_35_mutate_inner_target_coordinates(self):
        x=mk(mode='FULL')
        x['transport']['numeric_target_coordinates']=['0.2','0.3']
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_36_mutate_added_boundary_witness(self):
        x=mk(mode='WITNESS',witness=(F(3,2),F(3,2),F(1,2)))
        x['transport']['added_boundary_witness']=True
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_37_mutate_extra_dim_witness(self):
        x=mk(mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4)),linear=(L((0,0,1),F(-1,2)),))
        x['witness'][2]='3/4';x['transport']['symbolic_witness']['source'][2]='3/4'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_38_microcell_source_tamper(self):
        x=mk(mode='FULL')
        x['source']['microcells'][0]['angular_index']=1
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_39_unknown_forged_evidence(self):
        x=mk(linear=(L((0,0,1),0,'le'),))
        x['proof']={'rule':'fake'}
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_40_reject_extra_keys(self):
        x=mk(mode='FULL');x['infinite_proof']=True
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_41_split_forced_wrong_depth(self):
        x=mk(axes=A((0,4),(0,1),(0,1)),cells=(c((F(3),F(0))),),
             linear=(L((1,0,0),-2),),depth=1)
        x['search_depth']=0
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_42_mutate_strict_vs_nonstrict(self):
        x=mk(linear=(L((0,0,1),0),))
        x['source']['constraints'][0]['relation']='le'
        self.assertFalse(verify_m5_certificate(x).accepted)
    def test_43_independent_sample_no_false_proof(self):
        random.seed(6204)
        for _ in range(150):
            offset=random.randint(-2,3)
            axes=A((1,2),(1,2),(0,1))
            constraint=L((0,0,1),offset)
            proof=mk(axes=axes,linear=(constraint,),mode='EMPTY')
            vr=verify_m5_certificate(proof)
            self.assertTrue(vr.accepted,vr)
            if proof['claim']=='EMPTY_PROVED':
                for n in range(1,20):
                    z=F(n,20)
                    self.assertFalse(z+offset<0)
    def test_44_highdim_same_projection_diff_source(self):
        ax=A((1,2),(1,2),(0,1))
        p=(F(3,2),F(3,2),F(1,4));q=(F(3,2),F(3,2),F(3,4))
        cst=(L((0,0,1),F(-1,2)),)
        self.assertEqual(mk(axes=ax,mode='WITNESS',witness=p,linear=cst)['claim'],'WITNESS_PROVED')
        self.assertEqual(mk(axes=ax,mode='WITNESS',witness=q,linear=cst)['claim'],'UNKNOWN')

if __name__=='__main__':unittest.main()
