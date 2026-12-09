"""W11 bounded rational polynomial, geometry, and finite-dictionary tests."""
from __future__ import annotations
from unittest import TestCase
from fractions import Fraction as Q
from eml_t2a.agpm import moser_w11_core as c
from eml_t2a.agpm import moser_w11_checker as v
from eml_t2a.agpm import moser_w10_core as w

class W11Core(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full=c.solve(87,1089,True)
        cls.cells=c.intervals()
        cls.paths=w.dictionary()

    def test_001_schema(self):self.assertTrue(c.SCHEMA.startswith('agpm-moser-w11-'))
    def test_002_w10_parent_sha(self):self.assertEqual(len(c.PARENT_SHA),64)
    def test_003_61_cells(self):self.assertEqual(len(self.cells),61)
    def test_004_base_cells(self):self.assertEqual(self.cells[:32],w.subcells())
    def test_005_extra_cells(self):self.assertEqual(len(self.cells[32:]),29)
    def test_006_extra_centers(self):self.assertEqual(len({a for a,_,_ in self.cells[32:]}),29)
    def test_007_no_reflections(self):self.assertTrue(all(hand==1 for _,_,hand in self.cells))
    def test_008_radius_positive(self):self.assertTrue(all(r>0 for _,r,_ in self.cells))
    def test_009_extra_radius(self):self.assertTrue(all(r==Q(1,16384) for _,r,_ in self.cells[32:]))
    def test_010_center_bounds(self):self.assertTrue(all(-2<=t<=2 for t,r,e in self.cells[32:]))
    def test_011_no_duplicate_cells(self):self.assertEqual(len(self.cells),len(set(self.cells)))
    def test_012_dictionary(self):self.assertEqual(len(self.paths),1089)
    def test_013_exact_area(self):self.assertEqual(self.full['area'],Q('2503201126030615304295811/639431752123844143349760'))
    def test_014_w10_area(self):self.assertEqual(w.polygon(57)[1],v.OLD_AREA)
    def test_015_reduction(self):self.assertLess(self.full['area'],w.polygon(57)[1])
    def test_016_all_paths(self):self.assertEqual(len(self.full['placements']),1089)
    def test_017_selected_count(self):self.assertEqual(sum(self.full['usage']),1089)
    def test_018_new_angles(self):self.assertEqual(sum(self.full['usage'][32:]),40)
    def test_019_new_angle_probe(self):self.assertEqual(self.full['next_gap'],0)
    def test_020_usage_nonnegative(self):self.assertTrue(all(x>=0 for x in self.full['usage']))
    def test_021_slack_nonnegative(self):self.assertGreaterEqual(self.full['minimum_slack'],0)
    def test_022_quadratic_interior_peak(self):self.assertEqual(c.quadratic_range(Q(0),Q(2),Q(-1),Q(0),Q(2)),(Q(0),Q(1)))
    def test_023_quadratic_convex_endpoints(self):self.assertEqual(c.quadratic_range(Q(2),Q(0),Q(1),Q(-1),Q(1)),(Q(2),Q(3)))
    def test_024_zero_poly(self):self.assertTrue(c.exact_polynomial_nonpositive((Q(0),)*3,Q(0),Q(1)))
    def test_025_nonpositive(self):self.assertTrue(c.exact_polynomial_nonpositive((Q(-1),Q(0),Q(0)),Q(-1),Q(1)))
    def test_026_positive_vertex_rejected(self):self.assertFalse(c.exact_polynomial_nonpositive((Q(0),Q(2),Q(-1)),Q(0),Q(2)))
    def test_027_bad_interval(self):
        with self.assertRaises(ValueError):c.quadratic_range(Q(0),Q(1),Q(2),Q(1),Q(1))
    def test_028_sqrt_exact(self):self.assertEqual(c.ceil_sqrt_rational(Q(9,16)),Q(3,4))
    def test_029_sqrt_enclosure(self):
        k=c.ceil_sqrt_rational(Q(2))
        self.assertGreaterEqual(k*k,2)
        self.assertLess((k-Q(1,1<<32))**2,2)
    def test_030_negative_sqrt_rejected(self):
        with self.assertRaises(ValueError):c.ceil_sqrt_rational(Q(-1))
    def test_031_monotone_increasing(self):self.assertEqual(c.rotation_projection_upper(Q(0),Q(1),Q(0),Q(1,2)),Q(4,5))
    def test_032_monotone_decreasing(self):self.assertEqual(c.rotation_projection_upper(Q(0),Q(-1),Q(0),Q(1,2)),Q(0))
    def test_033_amplitude_global(self):self.assertEqual(c.rotation_projection_upper(Q(1),Q(0),-Q(1,4),Q(1,4)),Q(1))
    def test_034_exact_quadratic_coeffs(self):self.assertEqual(c.proof_coefficients((Q(1),Q(0)),(Q(1),Q(0)),(Q(0),Q(0)),Q(2),Q(1,2)),(-Q(1,2),Q(0),-Q(5,2)))
    def test_035_zero_rotation_placement(self):
        normals=w.NORMALS;rhs=tuple(x-Q(87,65536) for x in w.SUPPORTS)
        row=self.full['placements'][0];tr=tuple(Q(x) for x in row['translation'])
        self.assertTrue(c.validate_placement(self.paths[0],self.cells[row['angle_cell_index']],tr,rhs))
    def test_036_forged_bad_translation(self):
        rhs=tuple(x-Q(87,65536) for x in w.SUPPORTS)
        row=self.full['placements'][0]
        self.assertFalse(c.validate_placement(self.paths[0],self.cells[row['angle_cell_index']],(Q(100),Q(0)),rhs))
    def test_037_reflection_denied(self):
        with self.assertRaises(ValueError):c.positive_quadratic_support((Q(0),Q(0)),(Q(1),Q(0)),(Q(0),Q(0)),Q(2),Q(1,2),(Q(0),Q(1,128),-1))
    def test_038_wrong_limit(self):
        with self.assertRaises(ValueError):c.solve(87,0,False)
    def test_039_bad_step(self):
        with self.assertRaises(ValueError):c.solve(-1,1,False)
    def test_040_invalid_probe(self):
        with self.assertRaises(ValueError):c.solve(87,40,True)
    def test_041_prefix_solve(self):self.assertEqual(len(c.solve(87,40,False)['placements']),40)
    def test_042_independent_geometry(self):
        n,rhs=v.geometry()
        self.assertEqual(n,w.NORMALS)
        self.assertEqual(tuple(z-Q(87,65536) for z in rhs),tuple(z-Q(87,65536) for z in w.SUPPORTS))
    def test_043_independent_61_cells(self):self.assertEqual(v.angle_list(),self.cells)
    def test_044_independent_quadratic(self):self.assertEqual(v.poly_peak((Q(0),Q(2),Q(-1)),Q(0),Q(2)),Q(1))
    def test_045_sign_cross(self):
        for a,b in [(Q(1),Q(2)),(Q(-3),Q(1)),(Q(0),Q(1))]:
            self.assertGreaterEqual(c.rotation_projection_upper(a,b,-Q(1,16),Q(1,16)),
                (a*(1-Q(1,256))+2*b*Q(1,16))/(1+Q(1,256)))
