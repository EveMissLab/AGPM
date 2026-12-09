"""M6 finite-fiber quantified geometry and adversarial receipt tests."""
from __future__ import annotations
import copy
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell,CenterPoint
from eml_t2a.agpm.m3_micro import point_cell_status
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m6_fibers import make_m6_certificate
from eml_t2a.agpm.m6_checker import verify_m6_certificate

P=PiMicroCell((F(0),F(0)),0,0,0,2,0)
BASE=((F(1),F(2)),(F(1),F(2)))
FS=(F(0),F(1))
FORM=Band(0,F(0),F(4))

def L(coeffs,bias,rel='le'):
    return LinearBound(tuple(F(v) for v in coeffs),F(bias),rel)

PIECE=(L((1,0,-1),F(-3,2)),L((-1,0,1),F(1,2)))

def cert(mode='ALL_SOME',**kw):
    args=dict(base_axes=BASE,fibers=FS,cells=(P,),constraints=(),mode=mode,depth=2)
    args.update(kw)
    return make_m6_certificate(FORM,**args)

def accepted(c,status):
    v=verify_m6_certificate(c)
    if not v.accepted or v.verdict!=status:
        raise AssertionError(f'M6 unexpected {v}: expected {status}')
    return c

A='ACCEPTED_M6_'

class AGPMM6Test(unittest.TestCase):
    def test_01_allpair_sound(self):
        accepted(cert('ALL_PAIR'),A+'ALL_BASE_ALL_FIBERS_PROVED')
    def test_02_nopair_sound(self):
        accepted(cert('NO_PAIR',constraints=(L((0,0,1),1),)),A+'ALL_BASE_NO_FIBER_PROVED')
    def test_03_somepair_sound(self):
        accepted(cert('SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(0)),A+'EXISTS_PAIR_PROVED')
    def test_04_someall_same_basepoint(self):
        accepted(cert('SOME_ALL',point=(F(3,2),F(3,2))),A+'EXISTS_BASE_ALL_FIBERS_PROVED')
    def test_05_allsome_constant(self):
        accepted(cert('ALL_SOME'),A+'ALL_BASE_SOME_FIBER_PROVED')
    def test_06_allsome_piecewise_proved(self):
        c=cert('ALL_SOME',constraints=PIECE)
        self.assertEqual(c['proof']['rule'],'SPLIT_COVER')
        self.assertEqual((c['proof']['axis'],c['proof']['cut']),(0,'3/2'))
        accepted(c,A+'ALL_BASE_SOME_FIBER_PROVED')
    def test_07_piecewise_at_depth_zero_unknown(self):
        accepted(cert('ALL_SOME',constraints=PIECE,depth=0),'UNRESOLVED_ONLY')
    def test_08_one_fiber_unable_to_cover(self):
        accepted(cert('ALL_SOME',fibers=(F(0),),constraints=PIECE),'UNRESOLVED_ONLY')
    def test_09_late_fiber_invalidates_allpair(self):
        accepted(cert('ALL_PAIR',constraints=(L((0,0,1),F(-1,2)),)), 'UNRESOLVED_ONLY')
    def test_10_one_fiber_unchecked_invalidates_nopair(self):
        accepted(cert('NO_PAIR',constraints=(L((0,0,1),F(-1,2)),)), 'UNRESOLVED_ONLY')
    def test_11_someall_requires_one_same_basepoint(self):
        accepted(cert('SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),F(-1,2)),)), 'UNRESOLVED_ONLY')
    def test_12_somepair_requires_membership(self):
        with self.assertRaises(ValueError):cert('SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(2))
    def test_13_source_point_on_upper_boundary(self):
        accepted(cert('SOME_PAIR',point=(F(2),F(3,2)),selected_fiber=F(0)), 'UNRESOLVED_ONLY')
    def test_14_real_domain_empty_raises(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',base_axes=((F(1),F(1)),BASE[1]))
    def test_15_float_source_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',base_axes=((1.0,F(2)),BASE[1]))
    def test_16_float_fiber_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',fibers=(F(0),1.0))
    def test_17_duplicate_fibers_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',fibers=(F(0),F(0)))
    def test_18_unsorted_fibers_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',fibers=(F(1),F(0)))
    def test_19_empty_fiber_domain_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',fibers=())
    def test_20_wrong_affine_dimension_rejected(self):
        with self.assertRaises(ValueError):cert('NO_PAIR',constraints=(L((0,1),-1),))
    def test_21_too_many_axes_rejected(self):
        with self.assertRaises(ValueError):cert('ALL_PAIR',base_axes=(BASE[0],)*6)
    def test_22_bad_mode_rejected(self):
        with self.assertRaises(ValueError):cert('IMPOSSIBLE')
    def test_23_existential_missing_point_rejected(self):
        with self.assertRaises(ValueError):cert('SOME_ALL')
    def test_24_evaluation_random_samples_piecewise(self):
        accepted(cert('ALL_SOME',constraints=PIECE),A+'ALL_BASE_SOME_FIBER_PROVED')
        rng=random.Random(20261111)
        for _ in range(250):
            x=F(rng.randrange(1,1024),1024)+1
            y=F(rng.randrange(1,1024),1024)+1
            self.assertTrue(0<x<4)
            self.assertEqual(point_cell_status(P,(x,y)), 'MEMBER_PROVED')
            self.assertTrue(any(x-z<=F(3,2) and x-z>=F(1,2) for z in FS))
    def test_25_allpair_finite_samples(self):
        accepted(cert('ALL_PAIR'),A+'ALL_BASE_ALL_FIBERS_PROVED')
        for x in (F(1),F(5,4),F(7,4),F(2047,1024)):
            for z in FS:
                self.assertTrue(1<=x<2 and z in FS)
    def test_26_four_base_axes(self):
        dims=BASE+((F(0),F(1)),(F(0),F(1)))
        accepted(cert('ALL_PAIR',base_axes=dims,constraints=(L((0,0,1,1,0),-3),)),
                 A+'ALL_BASE_ALL_FIBERS_PROVED')
    def test_27_five_base_axes(self):
        dims=BASE+((F(0),F(1)),)*3
        accepted(cert('NO_PAIR',base_axes=dims,constraints=(L((0,0,0,0,1,0),1),)),
                 A+'ALL_BASE_NO_FIBER_PROVED')
    def test_28_center_angular_undefined(self):
        accepted(cert('SOME_PAIR',base_axes=((F(-1),F(1)),(F(-1),F(1))),
                      point=(F(0),F(0)),selected_fiber=F(0)), 'UNRESOLVED_ONLY')
    def test_29_missing_halfopen_point_is_not_witness(self):
        accepted(cert('SOME_PAIR',point=(F(2),F(1)),selected_fiber=F(1)), 'UNRESOLVED_ONLY')
    def test_30_unknown_does_not_become_proof(self):
        c=cert('ALL_SOME',constraints=PIECE,depth=0)
        self.assertEqual(c['claim'],'UNKNOWN')
        c['proof']={'rule':'CONSTANT_FIBER_SECTION','fiber':'0','m5':{}}
        self.assertFalse(verify_m6_certificate(c).accepted)

    # Adversarial mutations to accepted proofs must be rejected.
    def _mutated(self,base,modify):
        c=copy.deepcopy(base)
        modify(c)
        self.assertFalse(verify_m6_certificate(c).accepted)
    def test_31_mutate_finite_claim_flag(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c.__setitem__('finite_fiber_only',False))
    def test_32_mutate_global_continuous_promotion(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['transport'].__setitem__('global_continuous_fiber_claim',True))
    def test_33_mutate_native_inner_index(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['transport'].__setitem__('native_inner_micro_index',0))
    def test_34_mutate_new_boundary(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['transport'].__setitem__('added_boundary_witness',True))
    def test_35_inject_fiber_without_certificate(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['fiber_values'].append('2'))
    def test_36_drop_fiber_keep_proof(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source'].__setitem__('fiber_values',['0']))
    def test_37_mutate_affine_coefficient(self):
        self._mutated(cert('ALL_PAIR',constraints=(L((0,0,1),-2),)),
                      lambda c:c['source']['constraints'][0]['coeffs'].__setitem__(2,'9'))
    def test_38_mutate_halfopen_root(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['base_axes'][0].__setitem__(1,'3/2'))
    def test_39_mutate_source_formula(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['formula'].__setitem__('upper','1'))
    def test_40_mutate_micro_sector(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['microcells'][0].__setitem__('angular_index',1))
    def test_41_mutate_quantified_axis_kind(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source'].__setitem__('quantified_axis','ALL_REAL_VALUES'))
    def test_42_mutate_mode(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c.__setitem__('mode','SOME_ALL'))
    def test_43_mutate_claim(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c.__setitem__('claim','EXISTS_PAIR_PROVED'))
    def test_44_remove_finite_fiber_record(self):
        self._mutated(cert('NO_PAIR',constraints=(L((0,0,1),1),)),
                      lambda c:c['proof']['records'].pop())
    def test_45_swap_fiber_records(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['proof']['records'].reverse())
    def test_46_replace_embedded_checker_claim(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['proof']['records'][0]['m5'].__setitem__('claim','EMPTY_PROVED'))
    def test_47_mutate_split_cut(self):
        self._mutated(cert('ALL_SOME',constraints=PIECE),lambda c:c['proof'].__setitem__('cut','5/4'))
    def test_48_swap_split_subtrees(self):
        def mod(c):
            p=c['proof'];p['left'],p['right']=p['right'],p['left']
        self._mutated(cert('ALL_SOME',constraints=PIECE),mod)
    def test_49_remove_split_branch(self):
        self._mutated(cert('ALL_SOME',constraints=PIECE),lambda c:c['proof'].__setitem__('right',{}))
    def test_50_replace_section_fiber(self):
        self._mutated(cert('ALL_SOME',constraints=PIECE),lambda c:c['proof']['left'].__setitem__('fiber','1'))
    def test_51_same_base_witness_requires_same_point(self):
        self._mutated(cert('SOME_ALL',point=(F(3,2),F(3,2))),
                      lambda c:c['proof']['records'][0]['m5'].__setitem__('witness',['1','1']))
    def test_52_pair_witness_wrong_fiber(self):
        self._mutated(cert('SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(0),
                           constraints=(L((0,0,1),-F(1,2)),)),
                      lambda c:c['witness'].__setitem__('fiber','1'))
    def test_53_pair_witness_wrong_base_point(self):
        self._mutated(cert('SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(0)),
                      lambda c:c['witness']['base_point'].__setitem__(1,'7/4'))
    def test_54_forget_same_base_record(self):
        self._mutated(cert('SOME_ALL',point=(F(3,2),F(3,2))),
                      lambda c:c['proof']['records'].pop())
    def test_55_forged_leaves_without_proof(self):
        self._mutated(cert('ALL_SOME',constraints=PIECE),
                      lambda c:c['proof']['left'].__setitem__('m5',{}))
    def test_56_bad_pi_precision(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source'].__setitem__('pi_terms',99))
    def test_57_noncanonical_fraction(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['fiber_values'].__setitem__(0,'0/1'))
    def test_58_bool_depth_not_integer(self):
        self._mutated(cert('ALL_SOME'),lambda c:c.__setitem__('search_depth',True))
    def test_59_bad_halfopen_bounds(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source']['base_axes'][0].__setitem__(0,'2'))
    def test_60_extra_source_key(self):
        self._mutated(cert('ALL_PAIR'),lambda c:c['source'].__setitem__('claims_all_real',True))

if __name__=='__main__':unittest.main()
