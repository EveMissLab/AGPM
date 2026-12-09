"""Finite exact regression tests only; see theorem proofs in paper/.
Run: python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'code'))
from check_r01 import (Rect,center_square,overlaps_exact,pivot_radius,lifted_radius,
                       area_coefficient,volume_coefficient,interval_intersection,
                       are_pairwise_intersecting,boxes_pairwise_overlap_but_no_common,
                       render,certificate,verify_core)


class TestExactR01(unittest.TestCase):
    def test_pivot_endpoint(self): self.assertEqual(pivot_radius(F(0)), F(1))
    def test_pivot_quarter(self): self.assertEqual(pivot_radius(F(1,4)), F(3,4))
    def test_pivot_center(self): self.assertEqual(pivot_radius(F(1,2)), F(1,2))
    def test_pivot_reflection(self): self.assertEqual(pivot_radius(F(1,4)),pivot_radius(F(3,4)))
    def test_invalid_pivot_negative(self):
        with self.assertRaises(ValueError): pivot_radius(F(-1,4))
    def test_invalid_pivot_over(self):
        with self.assertRaises(ValueError): pivot_radius(F(5,4))
    def test_lifted_center(self): self.assertEqual(lifted_radius(F(0)),F(1,2))
    def test_lifted_mid(self): self.assertEqual(lifted_radius(F(1,2)),F(3,4))
    def test_lifted_outer(self): self.assertEqual(lifted_radius(F(1)),F(1))
    def test_invalid_depth(self):
        with self.assertRaises(ValueError): lifted_radius(F(-1,2))
    def test_center_area_coeff(self): self.assertEqual(area_coefficient(F(0)),F(1,4))
    def test_middle_area_coeff(self): self.assertEqual(area_coefficient(F(1,2)),F(9,16))
    def test_outer_area_coeff(self): self.assertEqual(area_coefficient(F(1)),F(1))
    def test_volume_coeff(self): self.assertEqual(volume_coefficient(),F(7,12))
    def test_scaled_volume_coeff(self): self.assertEqual(volume_coefficient(F(2),F(3)),F(7))
    def test_area_monotone(self):
        self.assertLess(area_coefficient(F(0)),area_coefficient(F(1,2)))
        self.assertLess(area_coefficient(F(1,2)),area_coefficient(F(1)))
    def test_rect_area(self): self.assertEqual(center_square(F(3,2)).area,F(9,4))
    def test_rect_invalid(self):
        with self.assertRaises(ValueError): Rect(F(0),F(0),F(0),F(1))
    def test_nested_union(self):
        v=overlaps_exact(tuple(center_square(s) for s in [F(2),F(3,2),F(1)]))
        self.assertEqual(v['union'],F(4))
    def test_nested_sum(self):
        v=overlaps_exact(tuple(center_square(s) for s in [F(2),F(3,2),F(1)]))
        self.assertEqual(v['sum_area'],F(29,4))
    def test_nested_overcount(self):
        v=overlaps_exact(tuple(center_square(s) for s in [F(2),F(3,2),F(1)]))
        self.assertEqual(v['overcount'],F(13,4))
    def test_nested_moment2(self):
        v=overlaps_exact(tuple(center_square(s) for s in [F(2),F(3,2),F(1)]))
        self.assertEqual(v['moment2'],F(63,4))
    def test_nested_cs_lower(self):
        v=overlaps_exact(tuple(center_square(s) for s in [F(2),F(3,2),F(1)]))
        self.assertEqual(v['cs_lower_bound'],F(841,252))
        self.assertLessEqual(v['cs_lower_bound'],v['union'])
    def test_disjoint_rects(self):
        v=overlaps_exact((Rect(F(0),F(0),F(1),F(1)),Rect(F(2),F(0),F(3),F(1))))
        self.assertEqual(v['union'],F(2))
        self.assertEqual(v['overcount'],F(0))
    def test_two_intervals_touch(self):
        self.assertEqual(interval_intersection([(F(0),F(1,2)),(F(1,2),F(1))]),(F(1,2),F(1,2)))
    def test_two_intervals_disjoint(self):
        self.assertIsNone(interval_intersection([(F(0),F(1,4)),(F(1,2),F(1))]))
    def test_interval_pairwise_helly(self):
        X=[(F(1,10),F(7,10)),(F(2,5),F(4,5)),(F(1,2),F(9,10))]
        self.assertTrue(are_pairwise_intersecting(X))
        self.assertEqual(interval_intersection(X),(F(1,2),F(7,10)))
    def test_noninterval_fails_pairwise_to_global(self):
        self.assertTrue(boxes_pairwise_overlap_but_no_common())
    def test_deterministic_certificate(self):
        self.assertEqual(render(certificate()),render(certificate()))
    def test_certificate_json_utf8(self):
        data=render(certificate()).decode('utf-8')
        self.assertIn('FINITE-EXAMPLE-ONLY_NOT-FORMAL-PROOF',data)
    def test_all_exact_assertions(self): self.assertIn('circle',verify_core())

if __name__ == '__main__': unittest.main()
