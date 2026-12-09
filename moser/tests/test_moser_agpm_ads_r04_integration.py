"""Integration & adversarial tamper-rejection tests for AGPM x Moser ADS-R04."""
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

from eml_t2a.agpm import moser_ads_r04_checker as checker
from eml_t2a.agpm import moser_ads_r04_prover as prover


class TestMoserAdsR04IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce({
            'case_id': 'wetzel_radial_delta_1_16',
            'family_preset': 'wetzel_wedge_11_radial',
            'delta': '1/16',
            'rho': '1/8',
            'samples_per_segment': 4,
        })

    def test_checker_module_isolation_never_imports_any_core_or_prover(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_ads_r04_checker.py').read_text('utf-8')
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
            'moser_ads_r04_core',
            'moser_ads_r04_prover',
            'moser_ads_r03_core',
            'moser_ads_r03_prover',
            'moser_ads_r02_core',
            'moser_ads_r02_prover',
            'moser_kt_r01_core',
            'moser_kt_r01_prover',
        ):
            self.assertFalse(
                any(forbidden in name for name in imported),
                f'checker imported forbidden module {forbidden}: {imported}',
            )

    def test_valid_certificate_accepted(self):
        res = checker.verify(self.base_cert)
        self.assertTrue(res.accepted, res.detail)
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_ADS_R04')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            res = checker.verify(tampered)
            self.assertFalse(res.accepted, f'checker failed to reject promoted {forbidden_guard}')

    def test_reject_unconditional_universality_label_on_W_rat(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['wetzel_sector_circumscriber']['universality_status'] = 'UNCONDITIONAL_SELF_CONTAINED'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_narrow_wedge_angle_below_15_deg(self):
        tampered = copy.deepcopy(self.base_cert)
        # t_w = 1/8 gives tan(alpha) = 16/63 ~ 0.2539 < 2 - sqrt(3) = 0.2679 -> fails to contain 30-deg sector!
        tampered['wetzel_sector_circumscriber']['wedge_cayley_t'] = '1/8'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_W_rat_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['wetzel_sector_circumscriber']['area_W_rat_exact'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_inflated_layer1_h_lb_above_route_a_area(self):
        tampered = copy.deepcopy(self.base_cert)
        # h = 1/2 gives area ~0.236 > 219/1000, so Route A cannot exclude h = 1/2!
        tampered['quantifier_layer_1_unconditional_h_lb']['h_lb_unconditional_area_exclusion'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_fake_lower_h_cert_violating_halfplane(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['quantifier_layer_2_finite_suite_grid_ub']['h_cert_grid_ub_gamma_12'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_divergent_placement(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['placements'][0]['translation'] = ['2/1', '2/1']
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_union_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['overlap_certificate']['union_area'] = '9/10'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_saved_reference_replay_and_dual_hash_ledger_verify(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_ADS_R04_REFERENCE_REPLAY.json'
        smoke_path = ROOT / 'evidence/AGPM_MOSER_ADS_R04_LOCAL_SMOKE_SUMMARY.json'
        self.assertTrue(receipt_path.is_file(), 'missing ADS-R04 reference replay receipt')
        self.assertTrue(smoke_path.is_file(), 'missing ADS-R04 local smoke summary')
        data = json.loads(receipt_path.read_text('utf-8'))
        smoke = json.loads(smoke_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-ads-r04-reference-replay-v1')
        self.assertEqual(len(data['profiles']), 3)
        self.assertEqual(smoke['receipt_sha256'], checker.digest(data))
        # Verify source_sha256_ledger matches raw bytes of every formal source doc
        ledger = smoke['source_sha256_ledger']
        self.assertEqual(len(ledger), 4)
        for rel, expected_hash in ledger.items():
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, f'source_sha256 mismatch for {rel}')
        for p in data['profiles']:
            res = checker.verify(p['certificate'])
            self.assertTrue(res.accepted, f"{p['id']}: {res.detail}")

    def test_cloud_audit_r00_package_intact_in_repo(self):
        audit_root = ROOT / 'research/AGPM_Moser_Commit_6052996_Audit_20261123'
        self.assertTrue((audit_root / 'AUDIT.md').is_file())
        self.assertTrue((audit_root / 'verify_independent.py').is_file())
        self.assertTrue((audit_root / 'MANIFEST.sha256').is_file())


if __name__ == '__main__':
    unittest.main()
