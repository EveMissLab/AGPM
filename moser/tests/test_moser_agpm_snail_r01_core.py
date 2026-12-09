"""Core mathematical unit tests for AGPM x Moser SNAIL-R01."""
from __future__ import annotations

import ast
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_snail_r01_core as core


class TestMoserSnailR01Core(unittest.TestCase):
    def test_checker_has_zero_float_shapely_numpy_imports(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_snail_r01_checker.py').read_text('utf-8')
        tree = ast.parse(src)
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported.add(node.module)
                for alias in node.names:
                    imported.add(alias.name)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotEqual(node.func.id, 'float', 'checker must never call float()')
        for forbidden in ('shapely', 'numpy', 'matplotlib', 'moser_snail_r01_core', 'moser_snail_r01_prover'):
            self.assertFalse(any(forbidden in name for name in imported), f'checker imported {forbidden}')

    def test_adversarial_3_curves_exact_unit_length_and_closure(self):
        adv3 = core.build_adversarial_3_curves()
        self.assertEqual(len(adv3), 3)
        cmap = {c['curve_id']: c for c in adv3}
        for cid, c in cmap.items():
            self.assertEqual(sum(c['lengths'], F(0)), F(1), f'{cid} not unit length')
        self.assertEqual(cmap['ClosedTri345_P1']['vertices'][0], (F(0), F(0)))
        self.assertEqual(cmap['ClosedTri345_P1']['vertices'][-1], (F(0), F(0)))

    def test_unified_15_curve_suite_distinct(self):
        curves = core.build_unified_15_curve_suite()
        self.assertEqual(len(curves), 15)
        cids = {c['curve_id'] for c in curves}
        self.assertTrue({'ClosedTri345_P1', 'CombZigZag_8', 'DoubleHook_S', 'ClosedOct_P1', 'Broadworm4', 'UnitSeg'}.issubset(cids))

    def test_exact_grid_distance_predicate(self):
        occ = {(0, 0)}  # unit grid cell [0, 1/100] x [0, 1/100]
        # Point (3/100, 0) is at exact distance 2/100 from [0, 1/100] x [0, 1/100]
        self.assertTrue(core.is_strictly_outside_outer_grid(F(3, 100), F(0), F(19, 1000), occ, 100))
        self.assertFalse(core.is_strictly_outside_outer_grid(F(3, 100), F(0), F(2, 100), occ, 100))
        self.assertFalse(core.is_strictly_outside_outer_grid(F(1, 200), F(1, 200), F(1, 1000), occ, 100))


if __name__ == '__main__':
    unittest.main()
