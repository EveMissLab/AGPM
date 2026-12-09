"""Core mathematical unit tests for AGPM x Moser x Anchor-Depth Critical Sections (ADS-R02)."""
from __future__ import annotations

from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_ads_r02_core as core


class TestMoserAdsR02Core(unittest.TestCase):
    def test_normals_8_exact_unit_length_and_symmetry(self):
        self.assertEqual(len(core.NORMALS_8), 8)
        for k, (nx, ny) in enumerate(core.NORMALS_8):
            self.assertEqual(nx * nx + ny * ny, F(1))
            opp = core.NORMALS_8[(k + 4) % 8]
            self.assertEqual(opp, (-nx, -ny))

    def test_section_family_strict_monotonicity_and_anchor_disk_universality(self):
        for name, preset in core.FAMILY_PRESETS.items():
            s0, s1 = preset['s0'], preset['s1']
            for k in range(8):
                self.assertGreater(s0[k], F(0))
                self.assertLessEqual(s0[k], s1[k])
                self.assertGreaterEqual(s1[k], F(1, 2), f'{name} fails D_0 containment at {k}')
            _, a0 = core.polygon_from_supports(core.NORMALS_8, s0)
            _, a_half = core.polygon_from_supports(core.NORMALS_8, core.support_at_depth(s0, s1, F(1, 2)))
            _, a1 = core.polygon_from_supports(core.NORMALS_8, s1)
            self.assertLess(a0, a_half)
            self.assertLess(a_half, a1)
            self.assertEqual(a1, F(13, 15))

    def test_closed_pythagorean_octagon_exact_closure_and_tangential_inradius(self):
        oct_c = core.build_closed_pythagorean_octagon()
        self.assertEqual(oct_c['vertices'][0], (F(0), F(0)))
        self.assertEqual(oct_c['vertices'][-1], (F(0), F(0)))
        self.assertEqual(len(oct_c['lengths']), 8)
        self.assertEqual(sum(oct_c['lengths'], F(0)), F(1))

        witness = core.exact_octagon_inscribed_disk_witness(oct_c)
        self.assertEqual(witness['center'], ['1/20', '3/20'])
        self.assertEqual(witness['inradius'], '3/20')
        self.assertEqual(witness['min_width_lower_bound'], '3/10')
        for e in witness['edge_distances']:
            self.assertEqual(e['distance_from_center'], '3/20')

    def test_unconditional_interior_lower_bound_exact_values(self):
        oct_c = core.build_closed_pythagorean_octagon()
        witness = core.exact_octagon_inscribed_disk_witness(oct_c)

        narrow = core.FAMILY_PRESETS['pythagorean_5_12_13_narrow']
        lb_n = core.unconditional_h_star_lower_bound(narrow['s0'], narrow['s1'], witness)
        self.assertEqual(lb_n['h_lb_exact'], '1/15')
        self.assertEqual(lb_n['area_at_h_lb_exact'], '1443/6250')

        bal = core.FAMILY_PRESETS['pythagorean_5_12_13_balanced']
        lb_b = core.unconditional_h_star_lower_bound(bal['s0'], bal['s1'], witness)
        self.assertEqual(lb_b['h_lb_exact'], '1/36')

    def test_unified_10_curve_suite_exact_distinct_se2_count(self):
        curves = core.build_unified_10_curve_suite()
        self.assertEqual(len(curves), 10)
        cids = [c['curve_id'] for c in curves]
        self.assertIn('UnitSeg', cids)
        self.assertIn('ClosedOct_P1', cids)
        self.assertIn('V_t2', cids)

    def test_ads1_baseline_exact_identities(self):
        b = core.ads1_baseline_block()
        self.assertEqual(b['frustum_r01_2']['volume_over_pi'], '7/12')
        ns = b['nested_squares_r01_3']
        self.assertEqual(ns['union_area'], '4/1')
        self.assertEqual(ns['sum_areas'], '29/4')
        self.assertEqual(ns['overcount_excess'], '13/4')
        self.assertEqual(ns['second_moment'], '63/4')
        self.assertEqual(ns['cs_lower_bound'], '841/252')
        self.assertEqual(b['helly_1d_example']['common_intersection'], ['1/2', '7/10'])
        self.assertTrue(b['helly_1d_example']['non_interval_pairwise_fails_triple'])
        self.assertEqual(b['counterexample_r01_a']['seg_endpoint_dist_sq'], '1/1')
        self.assertEqual(b['counterexample_r01_a']['v90_endpoint_dist_sq'], '1/2')

    def test_narrow_critical_section_exact_bounds(self):
        cert = core.produce({
            'case_id': 'narrow_test',
            'family_preset': 'pythagorean_5_12_13_narrow',
            'delta': '1/16',
            'rho': '1/8',
            'samples_per_segment': 4,
        })
        hlb = core.parse_f(cert['unconditional_interior_bound']['h_star_lower_bound']['h_lb_exact'])
        hcert = core.parse_f(cert['critical_section_finite_suite']['h_cert_gamma'])
        area_cert = core.parse_f(cert['critical_section_finite_suite']['area_at_h_cert'])
        area_h1 = core.parse_f(cert['section_family']['area_h1_anchor_octagon'])
        self.assertEqual(hlb, F(1, 15))
        self.assertEqual(hcert, F(13, 56))
        self.assertEqual(area_cert, F(811739, 2352000))
        self.assertLess(F(0), hlb)
        self.assertLessEqual(hlb, hcert)
        self.assertLess(hcert, F(1))
        self.assertLess(area_cert, area_h1)
        # Check tightness of unconditional lower bound on ClosedOct_P1
        oct_pl = [p for p in cert['critical_section_finite_suite']['placements'] if p['curve_id'] == 'ClosedOct_P1'][0]
        self.assertEqual(core.parse_f(oct_pl['h_certified']), hlb)


if __name__ == '__main__':
    unittest.main()
