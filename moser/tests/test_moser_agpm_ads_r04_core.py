"""Core mathematical unit tests for AGPM x Moser x Anchor-Depth R04:
Asymmetric Wetzel-Sector-Enclosing Family & Quantifier-Separated Audit Bridge.
"""
from __future__ import annotations

import ast
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_ads_r04_core as core


class TestMoserAdsR04Core(unittest.TestCase):
    def test_zero_float_calls_in_core_and_checker(self):
        for rel in (
            'src/eml_t2a/agpm/moser_ads_r04_core.py',
            'src/eml_t2a/agpm/moser_ads_r04_checker.py',
        ):
            tree = ast.parse((ROOT / rel).read_text('utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotEqual(node.func.id, 'float', f'forbidden float() call in {rel}')

    def test_wetzel_circumscriber_strictly_contains_30_deg_sector_and_beats_11_over_42(self):
        wc = core.wetzel_circumscriber_proof_block()
        self.assertTrue(wc['strictly_contains_30_deg_wedge'])
        self.assertTrue(wc['strictly_beats_audit_11_over_42_barrier'])
        self.assertEqual(wc['facet_count'], 11)
        area_w = core.parse_f(wc['area_W_rat_exact'])
        self.assertLess(area_w, F(11, 42))
        self.assertGreater(area_w, F(261799, 1000000))  # strictly above pi/12 since S_30deg subsetneq W_rat

    def test_both_asymmetric_presets_exclude_k0_and_h_lb_via_route_a(self):
        for name, preset in core.R04_FAMILY_PRESETS.items():
            _, a0 = core.polygon_from_supports(core.NORMALS_W11, preset['s0'])
            _, a1 = core.polygon_from_supports(core.NORMALS_W11, preset['s1'])
            self.assertLess(a0, F(219, 1000), f'{name} K_0 not below Route A bound')
            self.assertLess(a1, F(11, 42), f'{name} K_1 not below 11/42')
            hlb_blk = core.compute_unconditional_route_a_h_lb(core.NORMALS_W11, preset['s0'], preset['s1'])
            self.assertTrue(hlb_blk['excludes_all_h_le_h_lb_unconditionally'])
            self.assertLess(core.parse_f(hlb_blk['area_at_h_lb_exact']), F(219, 1000))

    def test_radial_and_anisotropic_12_curve_simultaneous_fit_below_11_over_42(self):
        for preset in core.R04_FAMILY_PRESETS:
            cert = core.produce({
                'case_id': f'{preset}_core_test',
                'family_preset': preset,
                'delta': '1/16',
                'rho': '1/8',
                'samples_per_segment': 4,
            })
            l1 = cert['quantifier_layer_1_unconditional_h_lb']
            l2 = cert['quantifier_layer_2_finite_suite_grid_ub']
            h_lb = core.parse_f(l1['h_lb_unconditional_area_exclusion'])
            h_cert = core.parse_f(l2['h_cert_grid_ub_gamma_12'])
            a_cert = core.parse_f(l2['area_at_h_cert'])
            self.assertLess(F(0), h_lb)
            self.assertLess(h_lb, h_cert)
            self.assertLess(h_cert, F(1))
            self.assertTrue(l2['strictly_below_11_over_42'])
            self.assertLess(a_cert, F(11, 42))
            self.assertEqual(len(l2['placements']), 12)


if __name__ == '__main__':
    unittest.main()
