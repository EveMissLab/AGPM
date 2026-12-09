"""Core mathematical unit tests for AGPM x Moser FBE-R04 (pure stdlib, zero floats)."""
from __future__ import annotations

import ast
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_fbe_r04_core as core
from eml_t2a.agpm import moser_fbe_r04_prover as prover


def _parse_q(s: str) -> F:
    a, b = s.split('/', 1)
    return F(int(a), int(b))


class TestMoserFbeR04Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cert = prover.produce()

    def test_zero_float_and_zero_third_party_in_core_and_checker(self):
        forbidden_pkgs = {'numpy', 'scipy', 'shapely', 'matplotlib', 'math'}
        for rel in (
            'src/eml_t2a/agpm/moser_fbe_r04_core.py',
            'src/eml_t2a/agpm/moser_fbe_r04_checker.py',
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

    def test_21_curve_enantiomer_complete_suite(self):
        suite = core.build_exact_21_curve_suite()
        self.assertEqual(len(suite), 21)
        cids = {c['curve_id'] for c in suite}
        self.assertEqual(len(cids), 21)
        for cid in (
            'UnitSeg', 'V_eq_97_56',
            'CrossAudit4_9_20', 'CrossAudit4_9_20_Mirror',
            'ShoulderArch4_11_25', 'ShoulderArch4_11_25_Mirror',
            'ShoulderArchPerturb4_217_85_21_177', 'ShoulderArchPerturb4_217_85_21_177_Mirror',
        ):
            self.assertIn(cid, cids)
        for cr in suite:
            self.assertEqual(sum(cr['lengths'], F(0)), F(1))

    def test_39_leaf_all_o2_farkas_unsat_vs_fbe_r03_robust_above_1_over_6000(self):
        u = self.cert['all_o2_farkas_unsat_certificate_vs_fbe_r03']
        self.assertEqual(u['target_hull_id'], 'FBE_R03_K_fbe3_4826c0e')
        self.assertEqual(u['excluded_curve_id'], 'ShoulderArchPerturb4_217_85_21_177')
        self.assertEqual(u['leaf_count'], 39)
        self.assertGreater(_parse_q(u['global_l1_robust_eps_exact']), F(1, 6000))
        self.assertTrue(u['strictly_robust_above_threshold'])

    def test_k4_opt_strictly_tightens_gpt6_frozen19_below_archimedes_pi_over_12(self):
        efh = self.cert['exact_free_boundary_hull_r04_opt']
        a3 = _parse_q(efh['parent_fbe_r03_area_exact'])
        a4_opt = _parse_q(efh['area_exact'])
        a4_frz = _parse_q(efh['gpt6_frozen19_area_exact'])
        self.assertEqual(efh['vertex_count'], 16)
        self.assertLess(F(219, 1000), a3)
        self.assertLess(a3, a4_opt)
        self.assertLess(a4_opt, a4_frz)
        self.assertLess(a4_frz, F(223, 71 * 12))
        owner_cids = {ow['curve_id'] for entry in efh['vertex_owners'] for ow in entry['owners']}
        self.assertIn('ShoulderArchPerturb4_217_85_21_177', owner_cids)
        self.assertIn('ShoulderArchPerturb4_217_85_21_177_Mirror', owner_cids)

    def test_exact_zero_residual_kkt_pillars(self):
        kkt = self.cert['exact_kkt_static_equilibrium_certificates']
        self.assertEqual([k['curve_id'] for k in kkt], ['UnitSeg', 'V_t1_3'])
        for kc in kkt:
            self.assertEqual(kc['exact_net_force'], ['0/1', '0/1'])
            self.assertEqual(kc['exact_net_torque'], '0/1')
            self.assertEqual(kc['sum_multipliers'], '1/1')

    def test_deterministic_canonical_digest(self):
        c2 = prover.produce()
        self.assertEqual(core.digest(self.cert), core.digest(c2))


if __name__ == '__main__':
    unittest.main()
