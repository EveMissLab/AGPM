"""Exact-rational W13 geometry and Bernstein lemmas: no floating-point inputs."""
from __future__ import annotations
import unittest
from fractions import Fraction as F
from pathlib import Path
import sys,random
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w13_core as c,moser_w13_checker as k
from eml_t2a.agpm import moser_w10_core as old

class W13CoreTests(unittest.TestCase):
    def test_001_catalog(self):
        self.assertEqual(len(c.cells()),65)
        self.assertEqual(len(set(c.cells())),65)
        self.assertTrue(all(h==1 and radius>0 for _,radius,h in c.cells()))
    def test_002_new_centers(self):
        self.assertEqual(c.cells()[63:][0][0],F(-6165,8192))
        self.assertEqual(c.cells()[64:][0][0],F(49291,65536))
    def test_003_pinned_parent(self):
        self.assertEqual(c.PARENT_SHA,k.PARENT_SHA)
        self.assertEqual(c.PARENT_COMMIT,k.PARENT_COMMIT)
    def test_004_geometry_unchanged_normals(self):
        self.assertEqual(len(old.NORMALS),8)
        self.assertTrue(all(a==b for a,b in zip(old.NORMALS,k.parent11.geometry()[0])))
    def test_005_area_strict(self):
        old_area=old.polygon(132)[1];a=old.polygon(136)[1]
        self.assertGreater(old_area,a)
        self.assertEqual(a,F('21995163560907901284712045/5626999418689828461477888'))
    def test_006_bernstein_constant(self):
        self.assertTrue(c.w12.bernstein_nonpositive((-F(1),0,0,0),F(-1),F(1)))
    def test_007_bernstein_positive(self):
        self.assertFalse(c.w12.bernstein_nonpositive((F(1),0,0,0),F(-1),F(1)))
    def test_008_boundary_touch(self):
        self.assertTrue(c.w12.bernstein_nonpositive((F(0),-F(1),0,0),F(0),F(1)))
    def test_009_wrong_interval(self):
        with self.assertRaises(ValueError):c.w12.bernstein_nonpositive((F(0),)*4,F(1),F(0))
    def test_010_invalid_depth(self):
        with self.assertRaises(ValueError):c.w12.bernstein_nonpositive((F(0),)*4,F(0),F(1),99)
    def test_011_square_nonpositive(self):
        self.assertTrue(k.all_nonpositive(k.cubic_controls((-F(1),F(2),-F(1),F(0)),F(0),F(1))))
    def test_012_centered_exact_translation(self):
        path=old.dictionary()[0]
        rhs=tuple(s-F(136,65536) for s in old.SUPPORTS)
        got=c.centroid_translation(path,old.NORMALS,rhs,c.cells()[63][0])
        self.assertIsNotNone(got)
        bounds=c.w12.endpoint_bounds(path,old.NORMALS,c.cells()[63][0])
        self.assertTrue(all(c.dot(n,got)+v<=h for n,v,h in zip(old.NORMALS,bounds,rhs)))
    def test_013_critical_negative(self):
        path=old.dictionary()[0]
        rhs=tuple(s-F(136,65536) for s in old.SUPPORTS)
        self.assertIsNotNone(c.certify_path(path,c.cells()[63],old.NORMALS,rhs))
    def test_014_critical_positive(self):
        path=old.dictionary()[126]
        rhs=tuple(s-F(136,65536) for s in old.SUPPORTS)
        self.assertIsNotNone(c.certify_path(path,c.cells()[64],old.NORMALS,rhs))
    def test_015_negative_width_rejected(self):
        p=old.dictionary()[0];h=tuple(s-F(136,65536) for s in old.SUPPORTS)
        self.assertIsNone(c.certify_path(p,(F(0),F(-1),1),old.NORMALS,h))
    def test_016_no_reflection(self):
        p=old.dictionary()[0];h=tuple(s-F(136,65536) for s in old.SUPPORTS)
        self.assertIsNone(c.certify_path(p,(F(0),F(1,1024),-1),old.NORMALS,h))
    def test_017_identical_knot_continuity(self):
        cell=c.cells()[63];l,t,r=cell[0]-cell[1],cell[0],cell[0]+cell[1]
        z=(F(0),F(0))
        self.assertEqual(k.polynomial((F(0),F(0)),(F(1),F(0)),l,t,z,z,F(1))[0],-F(1,2))
    def test_018_both_segment_endpoint_truth(self):
        p=old.dictionary()[848];cell=c.cells()[63];h=tuple(s-F(136,65536) for s in old.SUPPORTS)
        tr=c.certify_path(p,cell,old.NORMALS,h)
        self.assertIsNotNone(tr)
        knots=[cell[0]-cell[1],cell[0],cell[0]+cell[1]]
        for point in p:
            for n,v in zip(old.NORMALS,h):
                for u,a in zip(knots,tr):self.assertTrue(k.endpoint_ok(point,n,u,a,v))
    def test_019_symmetric_bijection(self):
        self.assertEqual(len(old.dictionary()),1089)
        self.assertEqual(len(set(old.dictionary())),1089)
    def test_020_rational_rejection_decimal(self):
        with self.assertRaises(ValueError):k.rational('0.5')
    def test_021_rational_rejection_bool(self):
        with self.assertRaises(ValueError):k.rational(True)
    def test_022_strict_schema(self):
        with self.assertRaises(ValueError):k.keys({'hello':1},('world',))
    def test_023_exact_cubic_derivative(self):
        p=(F(1),F(2),F(-3),F(4))
        l=F(-1,2);r=F(2,3)
        b=k.cubic_controls(p,l,r)
        self.assertEqual(b[0],k.eval_poly(p,l))
        self.assertEqual(b[3],k.eval_poly(p,r))
    def test_024_decasteljau_join(self):
        b=(F(-3),F(-1),F(-2),F(-4))
        l,r=k.split(b)
        self.assertEqual(l[0],b[0]);self.assertEqual(r[-1],b[-1]);self.assertEqual(l[-1],r[0])
    def test_025_rejected_positive_interior(self):
        p=(-F(1,10),F(1),-F(1),F(0))
        self.assertFalse(k.all_nonpositive(k.cubic_controls(p,F(0),F(1))))
    def test_026_source_budget(self):
        with self.assertRaises(ValueError):c.solve(0)
    def test_027_piecewise_polynomial_consistency(self):
        point=(F(1,2),F(-1,4));normal=(F(3,2),F(-1,3))
        l=F(-1,3);r=F(1,4);a=(F(1,10),F(2,9));b=(F(3,10),F(-1,5))
        poly=k.polynomial(point,normal,l,r,a,b,F(3))
        for u in (l,(l+r)/2,r):
            T=tuple(a[i]+(u-l)/(r-l)*(b[i]-a[i]) for i in (0,1))
            val=k.eval_poly(poly,u)
            nx,ny=normal;x,y=point
            expected= ((nx*x+ny*y)*(1-u*u)+2*u*(ny*x-nx*y) +
                        (1+u*u)*(k.dot(normal,T)+F(1,2)*(abs(nx)+abs(ny))-3))
            self.assertEqual(val,expected)

# Deterministic proof-kernel spot checks. Each asserts the Bernstein bound
# genuinely dominates the polynomial, not that sampling proves nonpositivity.
for n in range(12):
    def probe(self,n=n):
        rng=random.Random(7300+n)
        l=F(rng.randint(-30,0),23);r=F(rng.randint(1,30),19)
        p=tuple(F(rng.randint(-15,15),rng.randint(1,9)) for _ in range(4))
        b=k.cubic_controls(p,l,r)
        for j in range(33):
            u=l+(r-l)*F(j,32)
            self.assertLessEqual(k.eval_poly(p,u),max(b))
    setattr(W13CoreTests,f'test_028_bernstein_dominance_{n:02d}',probe)

if __name__=='__main__':unittest.main()
