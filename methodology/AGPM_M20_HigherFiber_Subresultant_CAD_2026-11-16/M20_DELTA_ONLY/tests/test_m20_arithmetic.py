from __future__ import annotations
import unittest
from fractions import Fraction as Q
from agpm_m20 import algebra as a
from agpm_m20.independent_checker import det_by_columns,subres_again

class RationalSturm(unittest.TestCase):
    def test_canonical(self):
        for bad in ('2/4','+1','00',' 1','1.0','nan','1/0','-0','01/3','1 /2'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):a.rat(bad)
    def test_irrational_sqrt_two(self):
        p=(Q(-2),Q(0),Q(1));self.assertEqual(a.count(p),2)
        intervals=a.isolate(p)
        self.assertEqual(len(intervals),2)
        self.assertTrue(intervals[0][1]<0<intervals[1][0])
        self.assertEqual([a.root_sign(p,(Q(0),Q(1)),iv) for iv in intervals],[-1,1])
        self.assertEqual([a.root_sign(p,p,iv) for iv in intervals],[0,0])
    def test_repeated_root(self):
        p=(Q(1),Q(-2),Q(1));self.assertEqual(a.squarefree(p),(Q(-1),Q(1)))
        self.assertEqual(a.count(p),1)
    def test_constant(self):
        self.assertEqual(a.count((Q(1),)),0)
        self.assertEqual(a.count((Q(0),)),0)
    def test_bound(self):
        p=(Q(-10),Q(1));self.assertTrue(a.cauchy_bound(p)>10)
    def test_squarefree_cubic(self):
        p=(Q(0),Q(-1),Q(0),Q(1))
        self.assertEqual(a.count(p),3)
        self.assertEqual(len(a.isolate(p)),3)
    def test_gcd_and_division(self):
        p=a.mul((Q(-1),Q(1)),(Q(2),Q(1)))
        q=a.mul((Q(-1),Q(1)),(Q(1),Q(1)))
        self.assertEqual(a.gcdp(p,q),(Q(-1),Q(1)))
        self.assertEqual(a.exact_div(p,(Q(-1),Q(1))),(Q(2),Q(1)))
    def test_minus_sign_infinity(self):
        self.assertEqual(a.count((Q(1),Q(0),Q(1))),0)
        self.assertEqual(a.count((Q(-1),Q(0),Q(1))),2)
        self.assertEqual(a.count((Q(0),Q(1))),1)

class SubresultantAudit(unittest.TestCase):
    def test_resultant_quadratic_linear(self):
        p=((Q(-2),),(Q(0),),(Q(1),))
        q=((Q(3),),(Q(2),))
        self.assertEqual(a.subresultants(p,q)[0][0],(Q(1),))
    def test_cubic_quadratic_chain(self):
        p=((Q(-2),),(Q(0),),(Q(0),),(Q(1),))
        q=((Q(-1),),(Q(0),),(Q(1),))
        self.assertEqual(a.subresultants(p,q),[((Q(3),),),((Q(-2),),(Q(1),))])
    def test_determinant_independent(self):
        mats=[[[a.ONE]],[[a.ONE,a.ZERO],[a.ZERO,a.ONE]],
              [[(Q(1),Q(1)), a.ONE],[(Q(0),Q(2)),(Q(4),Q(-1))]]]
        for mat in mats:
            with self.subTest(matrix=mat):self.assertEqual(a.det_dp(mat),det_by_columns(mat))
    def test_signed_subresultants_across_x(self):
        p=((Q(0),Q(-1)),(Q(0),),(Q(0),),(Q(1),))
        q=((Q(-1),),(Q(1),))
        self.assertEqual(a.subresultants(p,q),subres_again(p,q))
        self.assertEqual(a.subresultants(p,q)[0][0],(Q(-1),Q(1)))
    def test_rank_vs_gcd(self):
        cases=[((Q(-1),Q(0),Q(1)),(Q(-1),Q(1))),
               ((Q(-1),Q(0),Q(1)),(Q(-2),Q(1))),
               ((Q(0),Q(0),Q(1)),(Q(0),Q(1)))]
        for p,q in cases:
            with self.subTest(p=p,q=q):
                self.assertEqual(a.sylvester_special_rank(p,q),a.degree(a.gcdp(p,q)))
    def test_zero_resultant(self):
        p=((Q(-1),),(Q(0),),(Q(1),))
        self.assertEqual(a.subresultants(p,p)[0][0],a.ZERO)

if __name__=='__main__':unittest.main()
