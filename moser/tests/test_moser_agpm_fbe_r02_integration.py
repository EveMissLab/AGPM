"""Integration & adversarial tamper-rejection tests for AGPM x Moser FBE-R02."""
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

from eml_t2a.agpm import moser_fbe_r02_checker as checker
from eml_t2a.agpm import moser_fbe_r02_prover as prover


class TestMoserFbeR02IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce()

    def test_checker_module_isolation_never_imports_any_core_prover_or_third_party(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_fbe_r02_checker.py').read_text('utf-8')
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
        for forbidden in (
            'moser_fbe_r02_core',
            'moser_fbe_r02_prover',
            'moser_fbe_r01',
            'moser_fbe_r00',
            'moser_snail_r01',
            'moser_ads_r04',
            'moser_ads_r03',
            'moser_ads_r02',
            'moser_kt_r01',
            'numpy',
            'scipy',
            'shapely',
            'matplotlib',
            'math',
        ):
            self.assertFalse(
                any(forbidden in name for name in imported),
                f'checker imported forbidden module {forbidden}: {imported}',
            )

    def test_valid_certificate_accepted(self):
        res = checker.verify(self.base_cert)
        self.assertTrue(res.accepted, res.detail)
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_FBE_R02')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            self.assertFalse(checker.verify(tampered).accepted, f'failed to reject {forbidden_guard}')

    def test_reject_farkas_missing_leaf_or_duplicate_leaf(self):
        t_miss = copy.deepcopy(self.base_cert)
        t_miss['all_o2_farkas_unsat_certificates'][1]['leaves'].pop()
        t_miss['all_o2_farkas_unsat_certificates'][1]['leaf_count'] -= 1
        self.assertFalse(checker.verify(t_miss).accepted)

        t_dup = copy.deepcopy(self.base_cert)
        lf0 = copy.deepcopy(t_dup['all_o2_farkas_unsat_certificates'][0]['leaves'][0])
        t_dup['all_o2_farkas_unsat_certificates'][0]['leaves'].append(lf0)
        t_dup['all_o2_farkas_unsat_certificates'][0]['leaf_count'] += 1
        self.assertFalse(checker.verify(t_dup).accepted)

    def test_reject_farkas_tampered_multiplier_or_facet(self):
        t_mul = copy.deepcopy(self.base_cert)
        t_mul['all_o2_farkas_unsat_certificates'][0]['leaves'][0]['farkas_multipliers'][0] = '1/1'
        self.assertFalse(checker.verify(t_mul).accepted)

        t_fac = copy.deepcopy(self.base_cert)
        t_fac['all_o2_farkas_unsat_certificates'][1]['leaves'][0]['facets'][0] = 0
        self.assertFalse(checker.verify(t_fac).accepted)

    def test_reject_tampered_hull_area_or_vertex_owner(self):
        t_area = copy.deepcopy(self.base_cert)
        t_area['exact_free_boundary_hull_r02']['area_exact'] = '1/4'
        self.assertFalse(checker.verify(t_area).accepted)

        t_own = copy.deepcopy(self.base_cert)
        t_own['exact_free_boundary_hull_r02']['vertex_owners'][1]['owners'][0]['curve_id'] = 'UnitSeg'
        self.assertFalse(checker.verify(t_own).accepted)

    def test_reject_tampered_kkt_and_kt_bridge(self):
        t_kkt = copy.deepcopy(self.base_cert)
        t_kkt['exact_kkt_static_equilibrium_certificates'][2]['contacts'][0]['multiplier_lambda'] = '0/1'
        self.assertFalse(checker.verify(t_kkt).accepted)

        t_br = copy.deepcopy(self.base_cert)
        t_br['kt_r01_overlap_bridge']['placements'][0]['translation'] = ['2/1', '2/1']
        self.assertFalse(checker.verify(t_br).accepted)

    def test_saved_reference_replay_and_8doc_dual_hash_ledger_verify(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_FBE_R02_REFERENCE_REPLAY.json'
        smoke_path = ROOT / 'evidence/AGPM_MOSER_FBE_R02_LOCAL_SMOKE_SUMMARY.json'
        self.assertTrue(receipt_path.is_file(), 'missing FBE-R02 reference replay receipt')
        self.assertTrue(smoke_path.is_file(), 'missing FBE-R02 local smoke summary')
        data = json.loads(receipt_path.read_text('utf-8'))
        smoke = json.loads(smoke_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-fbe-r02-reference-replay-v1')
        self.assertEqual(smoke['receipt_sha256'], checker.digest(data))
        ledger = smoke['source_sha256_ledger']
        self.assertEqual(len(ledger), 8)
        for rel, expected_hash in ledger.items():
            self.assertIsNotNone(expected_hash, f'null source hash for {rel}')
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, f'source_sha256 mismatch for {rel}')
        res = checker.verify(data['certificate'])
        self.assertTrue(res.accepted, res.detail)

    def test_cross_audit_r01_package_archived_intact(self):
        root = ROOT / 'research/AGPM_Moser_FBE_Cross_Audit_R01_20261123'
        self.assertTrue((root / 'AGPM_Moser_FBE_Cross_Audit_R01_20261123.md').is_file())
        self.assertTrue((root / 'MANIFEST.sha256').is_file())


if __name__ == '__main__':
    unittest.main()
