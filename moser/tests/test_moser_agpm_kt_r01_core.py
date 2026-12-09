"""Core mathematical unit tests for AGPM x Moser x Kakeya Transfer (KT-R01)."""
from __future__ import annotations

from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_kt_r01_core as core


class TestMoserKtR01Core(unittest.TestCase):
    def test_exact_cayley_unit_norm_and_rot_mul(self):
        for t in (F(0), F(1, 3), F(-1, 2), F(1), F(2), F(-5, 7)):
            c, s = core.exact_cayley(t)
            self.assertEqual(c * c + s * s, F(1))
        u1 = core.exact_cayley(F(1, 2))
        u2 = core.exact_cayley(F(1, 3))
        prod = core.rot_mul(u1, u2)
        self.assertEqual(prod[0] ** 2 + prod[1] ** 2, F(1))

    def test_unit_polyline_exact_arc_length_and_vertices(self):
        v = core.build_unit_polyline('V_right', 'V_2seg', (F(1, 2), F(1, 2)), (F(1),))
        self.assertEqual(v['vertices'], ((F(0), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2))))
        self.assertEqual(core.dist_sq(v['vertices'][0], v['vertices'][1]), F(1, 4))
        self.assertEqual(core.dist_sq(v['vertices'][1], v['vertices'][2]), F(1, 4))
        self.assertEqual(core.dist_sq(v['vertices'][0], v['vertices'][2]), F(1, 2))

    def test_unit_polyline_rejects_non_unit_or_nonpositive_lengths(self):
        with self.assertRaises(ValueError):
            core.build_unit_polyline('bad1', 'V', (F(1, 3), F(1, 3)), (F(1),))
        with self.assertRaises(ValueError):
            core.build_unit_polyline('bad2', 'V', (F(0), F(1)), (F(1),))
        with self.assertRaises(ValueError):
            core.build_unit_polyline('bad3', 'V', (F(1, 2), F(1, 2)), ())

    def test_se2_canonical_signature_identifies_reversed_congruent_curve(self):
        # Symmetric V with +90 deg turn vs -90 deg turn are SE(2)-congruent as unoriented subsets!
        v_pos = core.build_unit_polyline('v_pos', 'V_2seg', (F(1, 2), F(1, 2)), (F(1),))
        v_neg = core.build_unit_polyline('v_neg', 'V_2seg', (F(1, 2), F(1, 2)), (F(-1),))
        s_pos = core.canonical_se2_signature(v_pos)
        s_neg = core.canonical_se2_signature(v_neg)
        self.assertEqual((s_pos['canon_lengths'], s_pos['canon_turns']), (s_neg['canon_lengths'], s_neg['canon_turns']))

        # Asymmetric 2-segment curve with lengths (1/3, 2/3) and +90 vs -90 ARE also congruent by reversing
        # because reversing swaps lengths to (2/3, 1/3) and flips turn sign, so (1/3,2/3,+90) != (1/3,2/3,-90)!
        a_pos = core.build_unit_polyline('a_pos', 'V_asym', (F(1, 3), F(2, 3)), (F(1),))
        a_neg = core.build_unit_polyline('a_neg', 'V_asym', (F(1, 3), F(2, 3)), (F(-1),))
        sa_pos = core.canonical_se2_signature(a_pos)
        sa_neg = core.canonical_se2_signature(a_neg)
        self.assertNotEqual(
            (sa_pos['canon_lengths'], sa_pos['canon_turns']),
            (sa_neg['canon_lengths'], sa_neg['canon_turns']),
        )

    def test_default_family_deduplicates_exact_duplicate(self):
        unique, dups = core.build_default_noncongruent_family()
        self.assertEqual(len(unique), 8)
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0]['curve_id'], 'V_t1_rev_dup')
        self.assertEqual(dups[0]['congruent_to'], 'V_t1')

    def test_rational_sqrt_gap_exceeds_exact_boundary(self):
        # |sqrt(9) - sqrt(4)| = 1: exceeds 9/10, does NOT exceed 1
        self.assertTrue(core.rational_sqrt_gap_exceeds(F(9), F(4), F(9, 10)))
        self.assertFalse(core.rational_sqrt_gap_exceeds(F(9), F(4), F(1)))
        self.assertTrue(core.rational_sqrt_gap_exceeds(F(4), F(9), F(9, 10)))
        self.assertFalse(core.rational_sqrt_gap_exceeds(F(2), F(2), F(0)))
        self.assertTrue(core.rational_sqrt_gap_exceeds(F(2), F(1), F(0)))

    def test_certified_inner_half_side_strict_euclidean_containment(self):
        for delta in (F(1, 4), F(1, 16), F(1, 32), F(1, 100)):
            h = core.certified_inner_half_side(delta)
            self.assertGreater(h, F(0))
            self.assertLessEqual(F(2) * h * h, delta * delta)

    def test_curve_family_multiplicity_never_double_counts_within_same_curve(self):
        # Two overlapping boxes belonging to the SAME curve 0 should have m=1 everywhere, excess=0!
        same_curve = [[(F(0), F(0), F(1), F(1)), (F(1, 2), F(0), F(3, 2), F(1))]]
        res = core.exact_curve_family_multiplicity(same_curve)
        self.assertEqual(res['union'], F(3, 2))
        self.assertEqual(res['mass'], F(3, 2))
        self.assertEqual(res['excess'], F(0))
        self.assertEqual(res['second'], F(3, 2))
        self.assertEqual(res['pair_sum'], F(0))

    def test_r00_three_rectangle_exact_values(self):
        m = core.exact_curve_family_multiplicity([[r] for r in core.R00_RECTS])
        self.assertEqual(m['union'], F(15, 16))
        self.assertEqual(m['mass'], F(11, 8))
        self.assertEqual(m['excess'], F(7, 16))
        self.assertEqual(m['second'], F(5, 2))
        self.assertEqual(m['pair_sum'], F(9, 16))
        self.assertEqual(m['cs_lower_bound'], F(121, 160))

    def test_excised_weighted_cs_strictly_improves_v_fan_lower_bound(self):
        cert = core.produce({
            'case_id': 'v_fan_4_delta_1_32',
            'family_mode': 'v_fan_4',
            'delta': '1/32',
            'rho': '1/4',
            'samples_per_segment': 6,
        })
        sc = cert['scenarios'][0]
        unweighted = core.parse_f(sc['overlap_certificate']['cs_lower_bound'])
        excised = core.parse_f(sc['apex_excised_weighted_cs']['cs_lower_bound'])
        union = core.parse_f(sc['overlap_certificate']['union_area'])
        self.assertGreater(excised, unweighted)
        self.assertLessEqual(excised, union)

    def test_convex_hull_area_exact_right_triangle(self):
        tri = ((F(0), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2)))
        self.assertEqual(core.convex_hull_area(tri), F(1, 8))


if __name__ == '__main__':
    unittest.main()
