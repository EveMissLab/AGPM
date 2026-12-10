"""Unit & adversarial tests for AGPM x Moser FBE-R00 Free-Boundary Equilibrium."""
from __future__ import annotations

import ast
import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_fbe_r00_checker as checker


class TestMoserFbeR00(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_FBE_R00_REFERENCE_REPLAY.json'
        cls.receipt_data = json.loads(receipt_path.read_text('utf-8'))
        cls.base_cert = cls.receipt_data['certificate']

    def test_checker_strictly_isolated_pure_stdlib_zero_float(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_fbe_r00_checker.py').read_text('utf-8')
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
        for forbidden in ('numpy', 'scipy', 'shapely', 'matplotlib', 'moser_fbe_r00_engine'):
            self.assertFalse(any(forbidden in name for name in imported), f'checker imported {forbidden}')

    def test_saved_receipt_figures_and_dual_hash_ledger_verify(self):
        smoke_path = ROOT / 'evidence/AGPM_MOSER_FBE_R00_LOCAL_SMOKE_SUMMARY.json'
        smoke = json.loads(smoke_path.read_text('utf-8'))
        self.assertEqual(smoke['receipt_sha256'], checker.digest(self.receipt_data))
        res = checker.verify(self.base_cert)
        self.assertTrue(res.accepted, res.detail)
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_SNAPSHOT_FBE_R00')

        # Verify both rendered figures exist and are non-empty PNGs
        self.assertEqual(len(smoke['rendered_figures']), 2)
        for rel in smoke['rendered_figures']:
            p = ROOT / rel
            self.assertTrue(p.is_file() and p.stat().st_size > 10000, f'missing or tiny figure {rel}')

        # Verify 6-document dual-hash ledger matches raw bytes
        ledger = smoke['source_sha256_ledger']
        self.assertEqual(len(ledger), 6)
        for rel, expected_hash in ledger.items():
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, f'source_sha256 mismatch for {rel}')

    def test_kkt_locked_pillars_present_and_asymmetry_positive(self):
        summ = self.base_cert['converged_numerical_summary']
        self.assertGreater(summ['spontaneous_central_asymmetry_index'], 0.10)
        self.assertEqual(summ['post_convergence_structured_pool_escapers'], 0)
        zero_resid_pillars = [p for p in summ['locked_pillars'] if p['kkt_residual'] == 0.0]
        self.assertGreaterEqual(len(zero_resid_pillars), 5)

    def test_reject_overclaimed_guards(self):
        for g in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][g] = True
            self.assertFalse(checker.verify(tampered).accepted, f'failed to reject promoted {g}')

    def test_reject_tampered_rational_hull_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['exact_rationalized_snapshot']['hull_area_exact'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_escaped_snapped_curve_vertex(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['exact_rationalized_snapshot']['snapped_placed_curves']['UnitSeg'][0] = ['-2/1', '0/1']
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_shrunk_curves_with_consistent_hull(self):
        # Added 2026-12-10 after the independent audit: shrinking every curve by 19/20 and recomputing
        # the hull consistently used to be accepted (area 0.2278, below the known lower bound).
        from fractions import Fraction as F
        tampered = copy.deepcopy(self.base_cert)
        snap = tampered['exact_rationalized_snapshot']
        k = F(19, 20)
        fs = lambda q: f'{q.numerator}/{q.denominator}'
        pts = []
        for cid, vl in snap['snapped_placed_curves'].items():
            nv = [[fs(F(x) * k), fs(F(y) * k)] for x, y in vl]
            snap['snapped_placed_curves'][cid] = nv
            pts += [(F(x), F(y)) for x, y in nv]
        hull = checker._exact_hull(pts)
        n = len(hull)
        area = sum((hull[i][0] * hull[(i + 1) % n][1] - hull[i][1] * hull[(i + 1) % n][0] for i in range(n)), F(0)) / 2
        snap['hull_vertices_exact'] = [[fs(x), fs(y)] for x, y in hull]
        snap['hull_vertex_count'] = n
        snap['hull_area_exact'] = fs(area)
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)
        self.assertIn('not unit length', res.detail)

    def test_reject_upgraded_evidence_level(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['converged_numerical_summary']['evidence_level'] = 'RIGOROUS_UPPER_BOUND'
        self.assertFalse(checker.verify(tampered).accepted)


if __name__ == '__main__':
    unittest.main()
