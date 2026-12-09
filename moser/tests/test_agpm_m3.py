"""M3 exact rational microannular source tests and adversarial receipts."""
import copy
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.core import certified_pi
from eml_t2a.agpm.m3_types import (PiMicroCell as Micro,CenterPoint as Center,
                                    parse_cell,ANGULAR_SCHEME)
from eml_t2a.agpm.m3_micro import (make_m3_certificate as produce,
                                   point_cell_status, projective_direction)
from eml_t2a.agpm.m3_checker import verify_m3_certificate as check

Z=(F(0),F(0))
def C(c=Z,n=0,p=0,j=0,q=0,l=0):
    return Micro(c,n,p,j,q,l)

def yes(cert,verdict):
    v=check(cert)
    assert v.accepted, v.detail
    assert v.verdict==verdict, (v.verdict,verdict)
    return cert

class AGPMM3Test(unittest.TestCase):
    def test_cardinal_direction_chart(self):
        for pt,k in [((F(2),F(0)),F(0)),((F(0),F(2)),F(1,4)),
                     ((F(-2),F(0)),F(1,2)),((F(0),F(-2)),F(3,4))]:
            self.assertEqual(projective_direction(pt,Z),k)

    def test_l1_diagonal_is_quarter_of_quadrant(self):
        self.assertEqual(projective_direction((F(2),F(2)),Z),F(1,8))
        self.assertEqual(projective_direction((F(-2),F(2)),Z),F(3,8))
        self.assertEqual(projective_direction((F(-2),F(-2)),Z),F(5,8))
        self.assertEqual(projective_direction((F(2),F(-2)),Z),F(7,8))

    def test_projective_high_resolution_not_uniform_angle(self):
        pt=(F(4),F(2)); self.assertEqual(projective_direction(pt,Z),F(1,12))
        self.assertEqual(point_cell_status(C(n=1,q=6,l=5),pt),'MEMBER_PROVED')
        self.assertEqual(point_cell_status(C(n=1,q=6,l=4),pt),'POINT_OUTSIDE_PROVED')

    def test_radial_microlevel(self):
        self.assertEqual(C(n=1,p=2,j=1).radial_coefficients(),(F(5,4),F(3,2)))
        self.assertEqual(point_cell_status(C(n=1,p=2,j=1),(F(4),F(0))),'MEMBER_PROVED')
        self.assertEqual(point_cell_status(C(n=1,p=2,j=1),(F(5),F(0))),'POINT_OUTSIDE_PROVED')

    def test_micro_center_requires_separate_center_type(self):
        self.assertEqual(point_cell_status(C(),Z),'POINT_OUTSIDE_PROVED')
        self.assertEqual(point_cell_status(Center(Z),Z),'MEMBER_PROVED')
        with self.assertRaises(ValueError): projective_direction(Z,Z)

    def test_axis_halfopen_assignment(self):
        self.assertEqual(point_cell_status(C(n=1,q=2,l=1),(F(0),F(4))),'MEMBER_PROVED')
        self.assertEqual(point_cell_status(C(n=1,q=2,l=0),(F(0),F(4))),'POINT_OUTSIDE_PROVED')
        self.assertEqual(point_cell_status(C(n=1,q=2,l=2),(F(-4),F(0))),'MEMBER_PROVED')

    def test_honest_pi_unknown(self):
        interval=certified_pi(1)
        near=(interval.lower+interval.upper)/2
        self.assertEqual(point_cell_status(C(n=1),(near,F(0)),1),'UNKNOWN')

    def test_never_implicit_float(self):
        with self.assertRaises(TypeError): C(c=(0.0,F(0)))
        with self.assertRaises(TypeError): produce('JOINT_WITNESS',(C(n=1),),point=(4.0,F(0)))

    def test_budgets_and_bool_rejected(self):
        with self.assertRaises(ValueError): C(n=257)
        with self.assertRaises(ValueError): C(p=17)
        with self.assertRaises(ValueError): C(q=4,l=16)
        with self.assertRaises(ValueError): C(p=0,j=1)
        with self.assertRaises(ValueError): C(n=True)

    def test_canonical_record_and_bad_scheme(self):
        a=C(n=1,p=4,j=3,q=4,l=0)
        self.assertEqual(parse_cell(a.record()),a)
        r=a.record();r['angular_scheme']='UNIFORM_RADIANS'
        with self.assertRaises(ValueError):parse_cell(r)

    def test_center_canonical(self):
        self.assertEqual(parse_cell(Center((F(1,3),F(-2))).record()),Center((F(1,3),F(-2))))
        r=C().record();r['center']=['0.0','0']
        with self.assertRaises(ValueError):parse_cell(r)

    def test_witness_simple(self):
        p=(F(4),F(0)); a=C(n=1,q=2,l=0)
        yes(produce('JOINT_WITNESS',(a,),point=p),'ACCEPTED_M3_WITNESS_PROVED')

    def test_witness_joint_centers(self):
        p=(F(4),F(0))
        a=C(n=1); b=C(c=(F(1),F(0)),n=0)
        yes(produce('JOINT_WITNESS',(a,b),point=p),'ACCEPTED_M3_WITNESS_PROVED')

    def test_false_witness_not_global_nonintersection(self):
        a=C(n=0);b=C(c=(F(1),F(0)),n=0)
        v=produce('JOINT_WITNESS',(a,b),point=(F(20),F(20)))
        yes(v,'REJECTED_POINT_AS_NONWITNESS')
        self.assertNotEqual(v['claim'],'EMPTY_PROVED')

    def test_witness_near_pi_unknown(self):
        pi=certified_pi(1)
        pt=((pi.lower+pi.upper)/2,F(0))
        yes(produce('JOINT_WITNESS',(C(n=1),),point=pt,pi_terms=1),'UNRESOLVED_ONLY')

    def test_disjoint_radial_concentric(self):
        a=C(n=1,p=1,j=0);b=C(n=1,p=1,j=1)
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)), 'ACCEPTED_M3_EMPTY_PROVED')['rule'], 'CONCENTRIC_RADIAL_DISJOINT')

    def test_disjoint_sectors_concentric(self):
        a=C(n=1,q=2,l=0);b=C(n=1,q=2,l=1)
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)),'ACCEPTED_M3_EMPTY_PROVED')['rule'], 'CONCENTRIC_SECTORS_DISJOINT')

    def test_disjoint_far_centers(self):
        a=C();b=C(c=(F(7),F(0)))
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)),'ACCEPTED_M3_EMPTY_PROVED')['rule'], 'FAR_CENTERS_OUTER_DISJOINT')

    def test_disjoint_nested_offset(self):
        a=C();b=C(c=(F(1),F(0)),n=2)
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)),'ACCEPTED_M3_EMPTY_PROVED')['rule'], 'NESTED_RADIUS_DISJOINT')

    def test_center_vs_micro(self):
        a=Center(Z);b=C()
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)),'ACCEPTED_M3_EMPTY_PROVED')['rule'],'CENTER_EXCLUDED_FROM_MICRO')

    def test_two_distinct_centers(self):
        self.assertEqual(yes(produce('JOINT_EMPTY',(Center(Z),Center((F(1),F(0))))),'ACCEPTED_M3_EMPTY_PROVED')['rule'],'DIFFERENT_CENTER_POINTS')

    def test_center_outside_other(self):
        a=Center(Z);b=C(c=(F(10),F(0)))
        self.assertEqual(yes(produce('JOINT_EMPTY',(a,b)),'ACCEPTED_M3_EMPTY_PROVED')['rule'],'CENTER_OUTSIDE_OTHER_CELL')

    def test_pairwise_intersect_but_triple_empty(self):
        a=C();b=C(c=(F(6),F(0)));c=C(c=(F(3),F(9,2)))
        for cells,p in [((a,b),(F(3),F(0))),
                        ((a,c),(F(3,2),F(9,4))),
                        ((b,c),(F(9,2),F(9,4)))]:
            yes(produce('JOINT_WITNESS',cells,point=p),'ACCEPTED_M3_WITNESS_PROVED')
        w=(F(13,36),F(13,36),F(5,18))
        cert=produce('JOINT_EMPTY',(a,b,c),weights=w)
        self.assertEqual(cert['rule'],'CONVEX_VARIANCE_DISJOINT')
        yes(cert,'ACCEPTED_M3_EMPTY_PROVED')

    def test_unknown_not_false_nonempty(self):
        a=C();b=C(c=(F(1),F(0)))
        x=produce('JOINT_EMPTY',(a,b))
        self.assertEqual(x['claim'],'UNKNOWN')
        yes(x,'UNRESOLVED_ONLY')

    def test_tampered_result_rejected(self):
        x=produce('JOINT_WITNESS',(C(n=1),),point=(F(4),F(0)))
        x['claim']='EMPTY_PROVED'
        self.assertFalse(check(x).accepted)

    def test_tampered_source_point_rejected(self):
        x=produce('JOINT_WITNESS',(C(n=1),),point=(F(4),F(0)))
        x['point']=['0','0']
        self.assertFalse(check(x).accepted)

    def test_tampered_angular_index_rejected(self):
        x=produce('JOINT_WITNESS',(C(n=1,q=2,l=0),),point=(F(4),F(0)))
        x['cells'][0]['angular_index']=1
        self.assertFalse(check(x).accepted)

    def test_tampered_shell_rejected(self):
        x=produce('JOINT_WITNESS',(C(n=1),),point=(F(4),F(0)))
        x['cells'][0]['shell']=2
        self.assertFalse(check(x).accepted)

    def test_anti_native_micro_and_boundary_forgery(self):
        x=produce('JOINT_EMPTY',(C(),C(c=(F(7),F(0)))))
        x['inner_transport']['native_inner_micro_index']=0
        self.assertFalse(check(x).accepted)
        y=produce('JOINT_EMPTY',(C(),C(c=(F(7),F(0)))))
        y['inner_transport']['new_boundary_point_witness']=True
        self.assertFalse(check(y).accepted)

    def test_tampered_variance_weights_rejected(self):
        cells=(C(),C(c=(F(6),F(0))),C(c=(F(3),F(9,2))))
        x=produce('JOINT_EMPTY',cells,weights=(F(13,36),F(13,36),F(5,18)))
        x['weights']=['0','0','1']
        self.assertFalse(check(x).accepted)

    def test_tampered_variance_centers_rejected(self):
        cells=(C(),C(c=(F(6),F(0))),C(c=(F(3),F(9,2))))
        x=produce('JOINT_EMPTY',cells,weights=(F(13,36),F(13,36),F(5,18)))
        x['cells'][2]['center']=['3','0']
        self.assertFalse(check(x).accepted)

    def test_forged_rule_rejected(self):
        x=produce('JOINT_EMPTY',(C(),C(c=(F(1),F(0)))))
        x['rule']='FAR_CENTERS_OUTER_DISJOINT'
        x['indices']=[0,1]
        x['claim']='EMPTY_PROVED'
        self.assertFalse(check(x).accepted)

    def test_noncanonical_and_extra_field_rejected(self):
        x=produce('JOINT_EMPTY',(C(),C(c=(F(7),F(0)))))
        x['cells'][0]['center']=['0.0','0']
        self.assertFalse(check(x).accepted)
        y=produce('JOINT_EMPTY',(C(),C(c=(F(7),F(0)))))
        y['injected']='some value'
        self.assertFalse(check(y).accepted)

    def test_swapped_indices_rejected_for_wrong_rule(self):
        x=produce('JOINT_EMPTY',(Center(Z),C()))
        x['indices']=[1,1]
        self.assertFalse(check(x).accepted)

    def test_many_rational_points_cross_checked(self):
        rng=random.Random(20261111)
        cells=[C(n=i,q=3,l=j) for i in range(4) for j in range(8)]
        for _ in range(180):
            c=rng.choice(cells)
            point=(F(rng.randint(-40,40),7),F(rng.randint(-40,40),7))
            cert=produce('JOINT_WITNESS',(c,),point=point,pi_terms=6)
            self.assertTrue(check(cert).accepted)

if __name__=='__main__': unittest.main()
