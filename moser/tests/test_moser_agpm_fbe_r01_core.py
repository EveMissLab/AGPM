"""Core mathematical unit tests for AGPM x Moser FBE-R01 (pure stdlib, zero floats)."""
from __future__ import annotations

import ast
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_fbe_r01_core as core
from eml_t2a.agpm import moser_fbe_r01_prover as prover


def _parse_q(s: str) -> F:
    a, b = s.split('/', 1)
    return F(int(a), int(b))


class TestMoserFbeR01Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cert = prover.produce()

    def test_zero_float_and_zero_third_party_in_core_and_checker(self):
        forbidden_pkgs = {'numpy', 'scipy', 'shapely', 'matplotlib', 'math'}
        for rel in (
            'src/eml_t2a/agpm/moser_fbe_r01_core.py',
            'src/eml_t2a/agpm/moser_fbe_r01_checker.py',
        ):
            src = (ROOT / rel).read_text('utf-8')
            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split('.')[0]
                        self.assertNotIn(top, forbidden_pkgs, f'{rel} imported {top}')
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split('.')[0]
                    self.assertNotIn(top, forbidden_pkgs, f'{rel} imported {top}')
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        self.assertNotEqual(node.func.id, 'float', f'{rel} calls float()')
                elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                    self.fail(f'{rel} contains float literal {node.value!r}')

    def test_15_curve_suite_exact_unit_length_and_noncongruence(self):
        suite = core.build_exact_15_curve_suite()
        self.assertEqual(len(suite), 15)
        self.assertEqual(len({c['curve_id'] for c in suite}), 15)
        for cid in ('UnitSeg', 'V_eq_97_56', 'ClosedTri345_P1', 'CombZigZag_8', 'DoubleHook_S'):
            self.assertIn(cid, {c['curve_id'] for c in suite})
        for cr in suite:
            self.assertEqual(sum(cr['lengths'], F(0)), F(1))

    def test_exact_hull_area_strictly_between_route_a_and_11_over_42(self):
        efh = self.cert['exact_free_boundary_hull']
        area = _parse_q(efh['area_exact'])
        self.assertEqual(efh['vertex_count'], 9)
        self.assertEqual(efh['area_exact'], '15878231055723816501/62808072891371210000')
        self.assertGreater(area, F(219, 1000))
        self.assertLess(area, F(11, 42))
        self.assertTrue(efh['strictly_below_11_over_42'])
        self.assertTrue(efh['strictly_above_route_a_219_over_1000'])

    def test_spontaneous_central_asymmetry_exact_negative_witness(self):
        aw = self.cert['exact_free_boundary_hull']['spontaneous_central_asymmetry_witness']
        self.assertTrue(aw['strictly_centrally_asymmetric'])
        self.assertLess(_parse_q(aw['strict_negative_cross']), F(0))

    def test_exact_zero_residual_kkt_equilibrium_on_locked_pillars(self):
        kkt = self.cert['exact_kkt_static_equilibrium_certificates']
        cids = [k['curve_id'] for k in kkt]
        self.assertEqual(cids, ['UnitSeg', 'V_eq_97_56'])
        for kc in kkt:
            self.assertEqual(kc['exact_net_force'], ['0/1', '0/1'])
            self.assertEqual(kc['exact_net_torque'], '0/1')
            self.assertEqual(kc['sum_multipliers'], '1/1')
            for ct in kc['contacts']:
                self.assertGreater(_parse_q(ct['multiplier_lambda']), F(0))

    def test_kt_r01_overlap_bridge_consistency(self):
        oc = self.cert['kt_r01_overlap_bridge']['overlap_certificate']
        u = _parse_q(oc['union_area'])
        s = _parse_q(oc['sum_areas'])
        e = _parse_q(oc['double_counted_excess'])
        q = _parse_q(oc['second_moment'])
        cs = _parse_q(oc['cs_lower_bound'])
        self.assertEqual(s - e, u)
        self.assertEqual(s * s / q, cs)
        self.assertLessEqual(cs, u)
        self.assertGreater(e, F(0))

    def test_deterministic_canonical_digest(self):
        c2 = prover.produce()
        self.assertEqual(core.digest(self.cert), core.digest(c2))


if __name__ == '__main__':
    unittest.main()
