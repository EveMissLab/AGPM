"""Core mathematical unit tests for AGPM x Moser x Anchor-Depth R03:
Global Exclusion, Finite Forcing Capacity, and Escape-Length Scale Duality.
"""
from __future__ import annotations

from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_ads_r03_core as core


class TestMoserAdsR03Core(unittest.TestCase):
    def test_r02_baseline_exact_geometry_and_compactness_box(self):
        b = core.r02_baseline_block()
        self.assertEqual(b['anchor_T_area'], '1/8')
        self.assertEqual(b['joint_T_and_S_area'], '1/4')
        self.assertEqual(b['rect_area'], '1/2')
        self.assertEqual(len(b['compactness_anchor_box_samples']), 3)
        for s in b['compactness_anchor_box_samples']:
            self.assertTrue(s['anchor_box_bounds_hold'])
        for sc in b['scaling_invariance_checks']:
            self.assertTrue(sc['area_ratio_equals_lambda_sq'])

    def test_broadworm_4seg_exact_unit_length_and_min_width_exceeds_219_500(self):
        bw = core.build_broadworm_4seg()
        self.assertEqual(sum(bw['lengths'], F(0)), F(1))
        wit = core.exact_hull_min_width_sq_witness(bw)
        w_sq = core.parse_f(wit['min_width_sq'])
        self.assertGreater(w_sq, F(219, 500) ** 2)
        # Consequently beta({UnitSeg, Broadworm4}) > 219/1000 = 0.219 unconditionally over ALL SE(2)^2
        self.assertGreater(w_sq / F(4), F(219, 1000) ** 2)

    def test_v_eq_97_56_exact_min_width_exceeds_2165_10000_half(self):
        veq = core.build_v_eq_97_56()
        self.assertEqual(sum(veq['lengths'], F(0)), F(1))
        wit = core.exact_hull_min_width_sq_witness(veq)
        w_sq = core.parse_f(wit['min_width_sq'])
        self.assertGreaterEqual(w_sq, F(5432, 12545) ** 2)

    def test_unconditional_r_univ_cover_beats_anchor_disk_archimedes(self):
        ru = core.unconditional_r_univ_proof_block()
        self.assertEqual(ru['r_univ_area_exact'], '29/50')
        self.assertEqual(ru['r_univ_diag_support_5_12_13'], '23/50')
        self.assertTrue(ru['strictly_beats_anchor_disk'])
        self.assertLess(core.parse_f(ru['cauchy_branch_width_ub']), core.parse_f(ru['certified_universal_width_ub']))
        self.assertLess(
            core.parse_f(ru['ellipse_branch_width_sq_ub']),
            core.parse_f(ru['certified_universal_width_ub']) ** 2,
        )

    def test_unified_12_curve_suite_distinct(self):
        curves = core.build_unified_12_curve_suite()
        self.assertEqual(len(curves), 12)
        cids = {c['curve_id'] for c in curves}
        self.assertTrue({'UnitSeg', 'V_t1', 'ClosedOct_P1', 'V_eq_97_56', 'Broadworm4'}.issubset(cids))

    def test_r03_narrow_unconditional_sandwich_and_micro_depth_gap(self):
        cert = core.produce({
            'case_id': 'narrow_core_test',
            'family_preset': 'r_univ_5_12_13_narrow',
            'delta': '1/16',
            'rho': '1/8',
            'samples_per_segment': 4,
        })
        sw = cert['alpha_c_unconditional_sandwich']
        self.assertEqual(sw['lower_bound_strict'], '219/1000')
        self.assertEqual(sw['upper_bound_universal_R_univ'], '29/50')
        self.assertEqual(sw['sandwich_width'], '361/1000')

        h_lb = core.parse_f(cert['unconditional_interior_depth_bound']['h_lb_strict'])
        h_cert = core.parse_f(cert['critical_section_12_curve_suite']['h_cert_gamma'])
        self.assertEqual(h_lb, F(94, 165))
        self.assertLess(h_lb, h_cert)
        self.assertLess(h_cert - h_lb, F(1, 50000))
        self.assertEqual(cert['critical_section_12_curve_suite']['binding_curves'], ['Broadworm4'])


if __name__ == '__main__':
    unittest.main()
