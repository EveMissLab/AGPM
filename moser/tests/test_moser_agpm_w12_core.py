"""W12 proof arithmetic and regression; only exact rational source objects."""
from fractions import Fraction as F
import unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w12_core as p,moser_w12_checker as c,moser_w10_core as w

class W12Core(unittest.TestCase):
    def test_01_catalog_count(self):self.assertEqual(len(p.cells()),63)
    def test_02_two_new_centers(self):self.assertEqual(p.cells()[-2:],((F(-385,512),F(1,65536),1),(F(385,512),F(1,65536),1)))
    def test_03_all_se2(self):self.assertTrue(all(t[2]==1 for t in p.cells()))
    def test_04_strictly_positive_denominator(self):self.assertTrue(all(1+(t-r)**2>0 for t,r,_ in p.cells()))
    def test_05_support_area(self):self.assertEqual(str(w.polygon(132)[1]),'109989287425132806388766969/28134997093449142307389440')
    def test_06_parent_area(self):self.assertEqual(str(w.polygon(87)[1]),'2503201126030615304295811/639431752123844143349760')
    def test_07_area_improved(self):self.assertLess(w.polygon(132)[1],w.polygon(87)[1])
    def test_08_nonpositive_constant(self):self.assertTrue(p.bernstein_nonpositive((F(-1),F(0),F(0),F(0)),F(-2),F(2)))
    def test_09_positive_constant(self):self.assertFalse(p.bernstein_nonpositive((F(1),F(0),F(0),F(0)),F(-2),F(2)))
    def test_10_boundary_touch_zero(self):self.assertTrue(p.bernstein_nonpositive((F(0),F(-1),F(0),F(0)),F(0),F(1)))
    def test_11_positive_interior(self):self.assertFalse(p.bernstein_nonpositive((F(-1,10),F(1),F(0),F(0)),F(0),F(1)))
    def test_12_cubic_nonnegative_counterexample(self):self.assertFalse(p.bernstein_nonpositive((F(-1,10),F(0),F(1),F(0)),F(-1),F(1)))
    def test_13_bad_depth(self):
        with self.assertRaises(ValueError):p.bernstein_nonpositive((F(0),)*4,F(0),F(1),-1)
    def test_14_bad_interval(self):
        with self.assertRaises(ValueError):p.bernstein_nonpositive((F(0),)*4,F(1),F(1))
    def test_15_cayley_isometric(self):
        for u in (F(0),F(1,2),F(-1,3),F(19,10)):
            co=(1-u*u)/(1+u*u);si=2*u/(1+u*u)
            self.assertEqual(co*co+si*si,1)
    def test_16_producer_checker_independent_math(self):
        co=(F(-1,3),F(2),F(-4),F(7))
        self.assertEqual(p.pval(co,F(1,5)),c.poly_eval(co,F(1,5)))
    def test_17_decasteljau_identity(self):
        abc=(F(-1),F(0),F(1),F(-2))
        l,r=c.de_casteljau_halves(abc)
        self.assertEqual(l[-1],r[0])
    def test_18_reject_unbounded_path_budget(self):
        for bad in (-1,0,1090,True):
            with self.assertRaises(ValueError):p.solve(bad)
    def test_19_grid_paths(self):self.assertEqual(len(w.dictionary()),1089)
    def test_20_first_path_unit_overcover(self):self.assertEqual(w.dictionary()[0][-1],(F(-1),F(-1)))
    def test_21_positive_tube_epsilon(self):self.assertEqual(p.EPS,F(1,2))
    def test_22_bernstein_producer_vs_checker(self):
        coeffs=(F(-17,10),F(3,7),F(-4,11),F(1,13))
        self.assertEqual(p.bernstein_nonpositive(coeffs,F(-1,5),F(1,5)),c.nonpositive(c.controls(coeffs,F(-1,5),F(1,5)),2))
    def test_23_placement_exist(self):
        poly=w.dictionary()[2];rhs=tuple(x-F(132,65536) for x in w.SUPPORTS)
        self.assertIsNotNone(p.find_placement(poly,w.NORMALS,rhs,p.cells()))
    def test_24_exact_40_path_solver(self):
        out=p.solve(40)
        self.assertEqual(len(out['placements']),40)
        self.assertTrue(out['nonconstant']>0)
        self.assertTrue(sum(out['usage'][61:])>0)
    def test_25_endpoint_quadratic_agrees(self):
        for u in (F(0),F(1,2),F(2,3),F(-3,5)):
            point=(F(-1,4),F(2,5));normal=(F(1),F(-2))
            self.assertEqual(p.exact_projection(point,normal,u),
                (c.projection_poly(point,normal)[0]+c.projection_poly(point,normal)[1]*u+c.projection_poly(point,normal)[2]*u*u)/(1+u*u))

# Each comparison is a separate regression of the polynomial identity; random is not a proof.
for k in range(16):
    def test_poly(self,k=k):
        point=(F(k-7,11),F(4-k,13)); normal=(F(2+k,7),F(5-k,9))
        left=F(-7,10);right=F(-69,100)
        a=(F(3,11),F(5,17));b=(F(4,11),F(6,17))
        limit=F(2)
        coeffs=p.cubic_coeffs(point,normal,left,right,a,b,limit)
        cp=c.curve_poly(point,normal,left,right,a,b,limit)
        self.assertEqual(coeffs,cp)
        for u in (left,(left+right)/2,right):
            trans=tuple(a[i]+(b[i]-a[i])*(u-left)/(right-left) for i in range(2))
            expr=p.exact_projection(point,normal,u)+w.dot(normal,trans)+F(1,2)*sum(map(abs,normal))-limit
            self.assertEqual(c.poly_eval(cp,u),(1+u*u)*expr)
    setattr(W12Core,'test_26_poly_identity_'+str(k).zfill(2),test_poly)

if __name__=='__main__':unittest.main()
