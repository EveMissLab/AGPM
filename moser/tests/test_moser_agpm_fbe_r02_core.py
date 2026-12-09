"""Core mathematical unit tests for AGPM x Moser FBE-R02 (pure stdlib, zero floats)."""
from __future__ import annotations

import ast
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_fbe_r02_core as core
from eml_t2a.agpm import moser_fbe_r02_prover as prover


def _parse_q(s: str) -> F:
    a, b = s.split('/', 1)
    return F(int(a), int(b))


class TestMoserFbeR02Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cert = prover.produce()

    def test_zero_float_and_zero_third_party_in_core_and_checker(self):
        forbidden_pkgs = {'numpy', 'scipy', 'shapely', 'matplotlib', 'math'}
        for rel in (
            'src/eml_t2a/agpm/moser_fbe_r02_core.py',
            'src/eml_t2a/agpm/moser_fbe_r02_checker.py',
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

    def test_17_curve_enantiomer_complete_suite(self):
        suite = core.build_exact_17_curve_suite()
        self.assertEqual(len(suite), 17)
        cids = {c['curve_id'] for c in suite}
        self.assertEqual(len(cids), 17)
        for cid in ('UnitSeg', 'V_eq_97_56', 'CrossAudit4_9_20', 'CrossAudit4_9_20_Mirror'):
            self.assertIn(cid, cids)
        for cr in suite:
            self.assertEqual(sum(cr['lengths'], F(0)), F(1))

    def test_both_all_o2_farkas_unsat_certs_robust_above_1_over_3000(self):
        unsats = self.cert['all_o2_farkas_unsat_certificates']
        self.assertEqual(len(unsats), 2)
        by_tid = {u['target_hull_id']: u for u in unsats}
        self.assertEqual(by_tid['FBE_R00_K_snap_52e6856']['leaf_count'], 27)
        self.assertEqual(by_tid['FBE_R01_K_fbe_ddc0995']['leaf_count'], 23)
        for u in unsats:
            self.assertGreater(_parse_q(u['global_l1_robust_eps_exact']), F(1, 3000))
            self.assertTrue(u['strictly_robust_above_threshold'])

    def test_12_vertex_hull_area_monotonic_and_below_11_over_42(self):
        efh = self.cert['exact_free_boundary_hull_r02']
        area2 = _parse_q(efh['area_exact'])
        area1 = _parse_q(efh['parent_fbe_r01_area_exact'])
        self.assertEqual(efh['vertex_count'], 12)
        self.assertGreater(area1, F(219, 1000))
        self.assertGreater(area2, area1)
        self.assertLess(area2, F(11, 42))
        # Verify BOTH CrossAudit enantiomers own extreme chamfer vertices on K_fbe2!
        owner_cids = {ow['curve_id'] for entry in efh['vertex_owners'] for ow in entry['owners']}
        self.assertIn('CrossAudit4_9_20', owner_cids)
        self.assertIn('CrossAudit4_9_20_Mirror', owner_cids)

    def test_3_exact_zero_residual_kkt_pillars(self):
        kkt = self.cert['exact_kkt_static_equilibrium_certificates']
        self.assertEqual([k['curve_id'] for k in kkt], ['UnitSeg', 'V_t1_3', 'V_eq_97_56'])
        for kc in kkt:
            self.assertEqual(kc['exact_net_force'], ['0/1', '0/1'])
            self.assertEqual(kc['exact_net_torque'], '0/1')
            self.assertEqual(kc['sum_multipliers'], '1/1')

    def test_deterministic_canonical_digest(self):
        c2 = prover.produce()
        self.assertEqual(core.digest(self.cert), core.digest(c2))


if __name__ == '__main__':
    unittest.main()
