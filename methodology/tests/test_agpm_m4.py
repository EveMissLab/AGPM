"""AGPM-M4 offline finite regressions and anti-tamper tests, not a Lean proof."""
from __future__ import annotations
import copy
import random
import sys
import unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.core import certified_pi
from eml_t2a.agpm.m1_formula import Band,Affine,AllOf,AnyOf,Negate
from eml_t2a.agpm.m3_types import PiMicroCell as M,CenterPoint
from eml_t2a.agpm.m3_micro import point_cell_status
from eml_t2a.agpm.m4_joint import make_m4_certificate,_micro_box_empty_rule,_micro_box_full
from eml_t2a.agpm.m4_checker import verify_m4_certificate
from eml_t2a.agpm.core import RationalBox

Z=(F(0),F(0))
def micro(center=Z,shell=0,rl=0,ri=0,al=0,ai=0):
    return M(center,shell,rl,ri,al,ai)

def B(xlo=0,xhi=4,ylo=0,yhi=1):
    return dict(base=(F(xlo),F(ylo)),step=(F(xhi)-F(xlo),F(yhi)-F(ylo)),
                level=0,key=(0,0))

def cert(formula,cell,mode='EMPTY',*,box=None,depth=0,point=None,weights=None,terms=12):
    return make_m4_certificate(formula,cells=tuple(cell),mode=mode,depth=depth,
                               pi_terms=terms,witness=point,weights=weights,
                               **(box or B()))


class AGPMM4Test(unittest.TestCase):
    def verdict(self,c):
        v=verify_m4_certificate(c)
        self.assertTrue(v.accepted,v.detail)
        return v.verdict

    def rej(self,c):
        v=verify_m4_certificate(c)
        self.assertFalse(v.accepted,v)
        self.assertEqual(v.verdict,'REJECTED')

    def test_00_conjunctive_band_micro_exclusion_without_split(self):
        c=cert(Band(0,F(0),F(2)),[micro((F(3),F(0)),al=2,ai=0)])
        self.assertEqual(c['evidence']['rule'],'RESTRICT_BANDS_MICRO_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_01_affine_split_composes_two_different_reasons(self):
        f=Affine((F(1),F(0)),F(-2),'lt')
        m=micro((F(3),F(0)),al=2,ai=0)
        u=cert(f,[m],depth=0)
        self.assertEqual(u['claim'],'UNKNOWN')
        self.assertEqual(self.verdict(u),'UNRESOLVED_ONLY')
        a=cert(f,[m],depth=1)
        self.assertEqual(a['evidence']['rule'],'SPLIT_EMPTY')
        child_rules={a['evidence']['left']['rule'],a['evidence']['right']['rule']}
        self.assertEqual(child_rules,{'SOURCE_FORMULA_EMPTY','GRID_MICRO_EMPTY'})
        self.assertEqual(self.verdict(a),'ACCEPTED_M4_EMPTY_PROVED')

    def test_02_more_depth_does_not_destroy_proof(self):
        c=cert(Affine((F(1),F(0)),F(-2),'lt'),[micro((F(3),F(0)),al=2)],depth=3)
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_03_source_formula_empty(self):
        c=cert(Band(0,F(20),F(21)),[micro()],depth=0)
        self.assertEqual(c['evidence']['rule'],'SOURCE_FORMULA_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_04_contradictory_required_bands(self):
        f=AllOf(Band(0,F(0),F(1)),Band(0,F(2),F(3)))
        c=cert(f,[micro()],depth=0)
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_05_deep_conjunction_narrowing(self):
        f=AllOf(Band(0,F(0),F(3)),AllOf(Band(0,F(0),F(2)),Band(1,F(0),F(1))))
        c=cert(f,[micro((F(3),F(0)),al=2,ai=0)],depth=0)
        self.assertEqual(c['evidence']['rule'],'RESTRICT_BANDS_MICRO_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_06_or_is_not_unsafely_narrowed(self):
        f=AnyOf(Band(0,F(0),F(2)),Band(0,F(3),F(4)))
        c=cert(f,[micro((F(3),F(0)),al=2)],depth=0)
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_07_negated_band_not_used_as_positive_constraint(self):
        f=Negate(Band(0,F(3),F(4)))
        c=cert(f,[micro((F(3),F(0)),al=2)],depth=0)
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_08_grid_vs_micro_angular_exclusion(self):
        c=cert(Band(0,F(0),F(4)),[micro((F(3),F(0)),al=2)],box=B(0,2,0,1))
        self.assertEqual(c['evidence']['method'],'ANGULAR_EXCLUDED')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_09_grid_vs_micro_radial_above(self):
        c=cert(Band(0,F(-10),F(200)),[micro()],box=B(20,21,0,1))
        self.assertEqual(c['evidence']['method'],'RADIAL_ABOVE')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_10_grid_vs_micro_radial_below(self):
        c=cert(Band(0,F(0),F(2)),[micro(shell=2)],box=B(0,1,0,1))
        self.assertEqual(c['evidence']['method'],'RADIAL_BELOW')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_11_center_outside_box(self):
        c=cert(Band(0,F(0),F(3)),[CenterPoint(Z)],box=B(1,2,1,2))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_12_center_formula_contradiction(self):
        f=Affine((F(1),F(0)),F(1),'lt')
        c=cert(f,[CenterPoint(Z)],box=B(-3,3,-1,1))
        self.assertEqual(c['evidence']['rule'],'CENTER_FORMULA_FALSE')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_13_center_true_is_not_automatically_full(self):
        c=cert(Band(0,F(-1),F(2)),[CenterPoint(Z)],mode='FULL',box=B(-1,1,-1,1))
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_14_m3_global_concentric_radial_exclusion(self):
        cells=[micro(shell=1,rl=1,ri=0),micro(shell=1,rl=1,ri=1)]
        c=cert(Band(0,F(-2),F(10)),cells,box=B(-2,9,-2,9))
        self.assertEqual(c['evidence']['rule'],'M3_GLOBAL_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_15_m3_global_sector_exclusion(self):
        cells=[micro(shell=1,al=2,ai=0),micro(shell=1,al=2,ai=1)]
        c=cert(Band(0,F(-6),F(6)),cells,box=B(-6,6,-6,6))
        self.assertEqual(c['evidence']['rule'],'M3_GLOBAL_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_16_three_center_pairwise_overlap_but_joint_empty(self):
        a=micro();b=micro((F(6),F(0)));d=micro((F(3),F(9,2)))
        w=(F(13,36),F(13,36),F(5,18))
        c=cert(Band(0,F(-2),F(9)),[a,b,d],weights=w,box=B(-2,9,-2,9))
        self.assertEqual(c['evidence']['rule'],'M3_GLOBAL_EMPTY')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')

    def test_17_full_formula_and_micro_same_box(self):
        c=cert(Band(0,F(0),F(5)),[micro(al=2,ai=0)],
               mode='FULL',box=B(1,2,1,2))
        self.assertEqual(c['evidence']['rule'],'SOURCE_AND_ALL_MICRO_FULL')
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_FULL_PROVED')

    def test_18_full_two_centers(self):
        cells=[micro(al=2,ai=0),micro((F(1,10),F(0)),al=2,ai=0)]
        c=cert(Band(0,F(0),F(3)),cells,mode='FULL',box=B(1,F(3,2),F(1,2),1))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_FULL_PROVED')

    def test_19_half_open_center_prevents_full(self):
        c=cert(Band(0,F(0),F(2)),[micro(al=0)],mode='FULL',box=B(0,1,0,1))
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_20_witness_same_source_rational_point(self):
        cells=[micro(al=2,ai=0),micro((F(1),F(0)),al=2,ai=0)]
        c=cert(Band(0,F(0),F(4)),cells,mode='WITNESS',point=(F(2),F(1)),box=B(1,3,0,2))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_WITNESS_PROVED')
        self.assertEqual(c['transport']['symbolic_point']['source'],['2','1'])

    def test_21_witness_rejects_half_open_upper_edge(self):
        c=cert(Band(0,F(0),F(3)),[micro()],mode='WITNESS',point=(F(2),F(1)),box=B(0,2,0,2))
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_22_witness_rejects_center_in_pi_micro(self):
        c=cert(Band(0,F(-1),F(1)),[micro()],mode='WITNESS',point=Z,box=B(-1,1,-1,1))
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_23_witness_with_centerpoint_atom(self):
        c=cert(Band(0,F(-1),F(1)),[CenterPoint(Z)],mode='WITNESS',point=Z,box=B(-1,1,-1,1))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_WITNESS_PROVED')

    def test_24_near_pi_interval_is_unresolved(self):
        p=certified_pi(1)
        approx=(p.lower+p.upper)/2
        c=cert(Band(0,approx,approx+F(1,10**7)),[micro(shell=1,al=2,ai=0)],
               mode='FULL',box=B(approx,approx+F(1,10**7),0,F(1,10**7)),terms=1)
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_25_wrong_claim_rejected(self):
        c=cert(Band(0,F(0),F(4)),[micro()],mode='FULL',box=B(0,4,0,4))
        c['claim']='FULL_PROVED'
        self.rej(c)

    def test_26_wrong_scope_rejected(self):
        c=cert(Band(0,F(0),F(4)),[micro()],mode='FULL')
        c['scope']='UNBOUNDED_RH_PROOF'
        self.rej(c)

    def test_27_swapped_M1_leaf_formula_rejected(self):
        c=cert(Band(0,F(20),F(21)),[micro()])
        c['evidence']['m1']['formula']['upper']='100'
        self.rej(c)

    def test_28_swapped_M3_cells_rejected(self):
        a=micro();b=micro((F(7),F(0)))
        c=cert(Band(0,F(-2),F(20)),[a,b],box=B(-1,9,-1,6))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_EMPTY_PROVED')
        if c['evidence']['rule']=='M3_GLOBAL_EMPTY':
            c['evidence']['m3']['cells'][1]['center']=['6','0']
        else:
            # If a local micro proof was chosen, change its index into an invalid claim.
            c['evidence']['index']=999
        self.rej(c)

    def test_29_change_split_cut_rejected(self):
        c=cert(Affine((F(1),F(0)),F(-2),'lt'),[micro((F(3),F(0)),al=2)],depth=1)
        self.assertEqual(c['evidence']['rule'],'SPLIT_EMPTY')
        c['evidence']['cut']='3'
        self.rej(c)

    def test_30_remove_split_child_rejected(self):
        c=cert(Affine((F(1),F(0)),F(-2),'lt'),[micro((F(3),F(0)),al=2)],depth=1)
        c['evidence'].pop('right')
        self.rej(c)

    def test_31_change_grid_source_rejected(self):
        c=cert(Affine((F(1),F(0)),F(-2),'lt'),[micro((F(3),F(0)),al=2)],depth=1)
        c['source']['grid']['step'][0]='6'
        self.rej(c)

    def test_32_swap_witness_between_receipts_rejected(self):
        c=cert(Band(0,F(0),F(4)),[micro()],mode='WITNESS',point=(F(2),F(1)),box=B(0,3,0,2))
        self.assertEqual(self.verdict(c),'ACCEPTED_M4_WITNESS_PROVED')
        c['evidence']['m3']['point']=['1','1']
        self.rej(c)

    def test_33_forged_full_micro_indices_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro(al=2)],mode='FULL',box=B(1,2,1,2))
        c['evidence']['micro_indices']=[]
        self.rej(c)

    def test_34_transport_numeric_target_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='WITNESS',point=(F(2),F(1)),box=B(0,3,0,2))
        c['transport']['numeric_target_coordinates']=['1/2','1/3']
        self.rej(c)

    def test_35_transport_added_boundary_witness_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='WITNESS',point=(F(2),F(1)),box=B(0,3,0,2))
        c['transport']['added_boundary_witness']=True
        self.rej(c)

    def test_36_native_inner_micro_index_forgery_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='FULL',box=B(1,2,1,2))
        c['transport']['native_inner_micro_index']=5
        self.rej(c)

    def test_37_invalid_pi_terms_tampering_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='FULL',box=B(1,2,1,2))
        c['source']['pi_terms']=1
        self.rej(c)

    def test_38_injected_extra_fields_rejected(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='FULL',box=B(1,2,1,2))
        c['source']['rh_zero']={'untrusted':True}
        self.rej(c)

    def test_39_float_input_rejected(self):
        with self.assertRaises((ValueError,TypeError)):
            make_m4_certificate(Band(0,F(0),F(5)),cells=(micro(),),mode='EMPTY',
                                 base=(0.0,F(0)),step=(F(3),F(2)),level=0,key=(0,0))

    def test_40_rejects_invalid_depth_budget(self):
        with self.assertRaises(ValueError):
            cert(Band(0,F(0),F(5)),[micro()],depth=5)

    def test_41_rejects_more_than_8_microcells(self):
        with self.assertRaises(ValueError):
            cert(Band(0,F(0),F(5)),[micro() for _ in range(9)])

    def test_42_rejects_negative_target_radius(self):
        with self.assertRaises(ValueError):
            make_m4_certificate(Band(0,F(0),F(5)),cells=(micro(),),mode='EMPTY',
                target_radius=F(-1),**B())

    def test_43_wrong_angular_projective_partition_not_upgraded(self):
        # M3 L1 chart places (4,2) in 5/64..6/64, not in equal-angle bin 4.
        c=cert(Band(0,F(0),F(6)),[micro(shell=1,al=6,ai=4)],
               mode='WITNESS',point=(F(4),F(2)),box=B(0,6,0,4))
        self.assertEqual(self.verdict(c),'UNRESOLVED_ONLY')

    def test_44_noninjective_projection_not_present_in_scope(self):
        c=cert(Band(0,F(0),F(5)),[micro()],mode='FULL',box=B(1,2,1,2))
        c['source']['grid']['key']=[False,0]
        self.rej(c)

    def test_45_randomized_micro_box_crosscheck(self):
        rng=random.Random(0xA6C0)
        for _ in range(220):
            cx=F(rng.randrange(-3,4));cy=F(rng.randrange(-3,4))
            shell=rng.randrange(0,3)
            al=rng.randrange(0,5);ai=rng.randrange(1<<al)
            c=micro((cx,cy),shell,0,0,al,ai)
            xl=F(rng.randrange(-5,6));yl=F(rng.randrange(-5,6))
            box=RationalBox(((xl,xl+F(rng.randint(1,3))),
                             (yl,yl+F(rng.randint(1,3)))))
            em=_micro_box_empty_rule(c,box,8)
            full=_micro_box_full(c,box,8)
            self.assertFalse(em and full)
            for k in range(5):
                pt=(box.axes[0][0]+F(k+1,6)*(box.axes[0][1]-box.axes[0][0]),
                    box.axes[1][0]+F(5-k,6)*(box.axes[1][1]-box.axes[1][0]))
                status=point_cell_status(c,pt,8)
                if em: self.assertNotEqual(status,'MEMBER_PROVED')
                if full: self.assertEqual(status,'MEMBER_PROVED')

    def test_46_checker_does_not_call_m4_producer(self):
        import eml_t2a.agpm.m4_joint as gen
        c=cert(Band(0,F(0),F(5)),[micro(al=2)],mode='FULL',box=B(1,2,1,2))
        orig=gen._micro_box_full
        try:
            gen._micro_box_full=lambda *args: (_ for _ in ()).throw(RuntimeError('broken producer'))
            self.assertEqual(self.verdict(c),'ACCEPTED_M4_FULL_PROVED')
        finally:
            gen._micro_box_full=orig

if __name__=='__main__': unittest.main()
