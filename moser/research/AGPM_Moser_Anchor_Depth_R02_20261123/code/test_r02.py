import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exact_geometry import pt, T, S, RECT, hull, area, scale, norm2, squared_distance, anchor_bounds, inside_convex

class ExactGeometryTests(unittest.TestCase):
    def test_anchor_has_three_points(self):
        self.assertEqual(len(hull(T)),3)
    def test_anchor_area(self):
        self.assertEqual(area(T), Q(1,8))
    def test_anchor_length(self):
        self.assertEqual(squared_distance(T[0],T[1]),Q(1,4))
        self.assertEqual(squared_distance(T[1],T[2]),Q(1,4))
    def test_segment_length(self):
        self.assertEqual(squared_distance(S[0],S[1]),1)
    def test_rectangle_area(self):
        self.assertEqual(area(RECT),Q(1,2))
    def test_joint_example_area(self):
        self.assertEqual(area(T+S),Q(1,4))
    def test_candidate_hull_lies_inside_rectangle(self):
        self.assertTrue(all(inside_convex(p,RECT) for p in T+S))
    def test_subset_area_monotonicity_sample(self):
        self.assertLessEqual(area(T+S),area(RECT))
    def test_triangle_anchor_xy_bound_1(self):
        self.assertTrue(anchor_bounds((pt(3,7),)))
    def test_triangle_anchor_xy_bound_2(self):
        self.assertTrue(anchor_bounds((pt(Q(17,11),Q(-19,7)),pt(Q(-2,9),Q(7,3)))))
    def test_triangle_anchor_xy_bound_3(self):
        self.assertTrue(anchor_bounds(tuple(pt(Q(x,7),Q(y,13)) for x in range(-5,6) for y in range(-3,4))))
    def test_scaling_area_rectangle(self):
        self.assertEqual(area(scale(RECT,Q(3,2))),Q(9,4)*area(RECT))
    def test_scaling_area_hull(self):
        self.assertEqual(area(scale(T+S,Q(7,5))),Q(49,25)*area(T+S))
    def test_degenerate_segment_has_zero_area(self):
        self.assertEqual(area(S),0)
    def test_convex_hull_of_triangle_equals_itself(self):
        self.assertEqual(area(T+ (pt(Q(1,3),Q(1,9)),)),area(T))
    def test_nonconvex_warning(self):
        # Nonconvex finite union has area 0, convexification of its point set can increase area.
        self.assertEqual(area(T),Q(1,8))
        self.assertGreater(area(T),0)
    def test_collinear_repetitions_do_not_increase_area(self):
        self.assertEqual(area(T+(T[0],T[1],T[2])),area(T))
    def test_scale_area_invariance_general(self):
        for k in (Q(1,3),Q(2,1),Q(11,7)):
            self.assertEqual(area(scale(T+S,k)),k*k*area(T+S))
    def test_inside_triangle_edge(self):
        self.assertTrue(inside_convex(pt(Q(1,2),Q(1,4)),T))
    def test_outside_triangle(self):
        self.assertFalse(inside_convex(pt(1,1),T))

if __name__=='__main__':
    unittest.main()
