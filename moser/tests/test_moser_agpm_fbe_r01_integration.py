"""Integration & adversarial tamper-rejection tests for AGPM x Moser FBE-R01."""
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

from eml_t2a.agpm import moser_fbe_r01_checker as checker
from eml_t2a.agpm import moser_fbe_r01_prover as prover


class TestMoserFbeR01IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce()

    def test_checker_module_isolation_never_imports_any_core_prover_or_third_party(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_fbe_r01_checker.py').read_text('utf-8')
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
            'moser_fbe_r01_core',
            'moser_fbe_r01_prover',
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
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_FBE_R01')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            res = checker.verify(tampered)
            self.assertFalse(res.accepted, f'checker failed to reject promoted {forbidden_guard}')

    def test_reject_tampered_hull_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['exact_free_boundary_hull']['area_exact'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_asymmetry_witness_edge(self):
        tampered = copy.deepcopy(self.base_cert)
        aw = tampered['exact_free_boundary_hull']['spontaneous_central_asymmetry_witness']
        aw['violated_hull_edge_idx'] = (aw['violated_hull_edge_idx'] + 1) % 9
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kkt_multiplier_sum_or_sign(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['exact_kkt_static_equilibrium_certificates'][0]['contacts'][0]['multiplier_lambda'] = '0/1'
        self.assertFalse(checker.verify(tampered).accepted)

        tampered2 = copy.deepcopy(self.base_cert)
        tampered2['exact_kkt_static_equilibrium_certificates'][0]['contacts'][0]['multiplier_lambda'] = '99/100'
        self.assertFalse(checker.verify(tampered2).accepted)

    def test_reject_tampered_kkt_edge_incidence(self):
        tampered = copy.deepcopy(self.base_cert)
        ct0 = tampered['exact_kkt_static_equilibrium_certificates'][0]['contacts'][0]
        ct0['hull_edge_idx'] = (ct0['hull_edge_idx'] + 2) % 9
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kkt_torque(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['exact_kkt_static_equilibrium_certificates'][1]['contacts'][0]['torque'] = '0/1'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_divergent_placement(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['placements'][0]['translation'] = ['2/1', '2/1']
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_union_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['overlap_certificate']['union_area'] = '9/10'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_saved_reference_replay_and_7doc_dual_hash_ledger_verify(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_FBE_R01_REFERENCE_REPLAY.json'
        smoke_path = ROOT / 'evidence/AGPM_MOSER_FBE_R01_LOCAL_SMOKE_SUMMARY.json'
        self.assertTrue(receipt_path.is_file(), 'missing FBE-R01 reference replay receipt')
        self.assertTrue(smoke_path.is_file(), 'missing FBE-R01 local smoke summary')
        data = json.loads(receipt_path.read_text('utf-8'))
        smoke = json.loads(smoke_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-fbe-r01-reference-replay-v1')
        self.assertEqual(smoke['receipt_sha256'], checker.digest(data))
        ledger = smoke['source_sha256_ledger']
        self.assertEqual(len(ledger), 7)
        for rel, expected_hash in ledger.items():
            self.assertIsNotNone(expected_hash, f'null source hash for {rel}')
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, f'source_sha256 mismatch for {rel}')
        res = checker.verify(data['certificate'])
        self.assertTrue(res.accepted, res.detail)


if __name__ == '__main__':
    unittest.main()
