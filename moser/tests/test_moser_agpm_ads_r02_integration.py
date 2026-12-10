"""Integration & adversarial tamper-rejection tests for AGPM x Moser ADS-R02."""
from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_ads_r02_checker as checker
from eml_t2a.agpm import moser_ads_r02_prover as prover


class TestMoserAdsR02IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce({
            'case_id': 'narrow_delta_1_16',
            'family_preset': 'pythagorean_5_12_13_narrow',
            'delta': '1/16',
            'rho': '1/8',
            'samples_per_segment': 4,
        })

    def test_checker_module_isolation_never_imports_core_or_prover(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_ads_r02_checker.py').read_text('utf-8')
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
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_ADS_R02')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            res = checker.verify(tampered)
            self.assertFalse(res.accepted, f'checker failed to reject promoted {forbidden_guard}')

    def test_reject_tampered_ads1_frustum_volume(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['ads1_baseline']['frustum_r01_2']['volume_over_pi'] = '1/2'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_ads1_nested_squares_cs(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['ads1_baseline']['nested_squares_r01_3']['cs_lower_bound'] = '4/1'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_k1_violating_anchor_disk_universality(self):
        tampered = copy.deepcopy(self.base_cert)
        # Shrink s1 below 1/2 so K_1 no longer contains radius-1/2 anchor disk D_0
        tampered['section_family']['s1'] = ['2/5'] * 8
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_octagon_inradius(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['unconditional_interior_bound']['octagon_inscribed_disk']['inradius'] = '1/4'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_h_lb_exact(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['unconditional_interior_bound']['h_star_lower_bound']['h_lb_exact'] = '1/10'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_fake_lower_h_cert_violating_halfplane(self):
        tampered = copy.deepcopy(self.base_cert)
        # Lower h_cert_gamma below binding curve's required depth
        tampered['critical_section_finite_suite']['h_cert_gamma'] = '1/5'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_area_at_h_cert(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['critical_section_finite_suite']['area_at_h_cert'] = '1/4'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_kt_bridge_divergent_placement(self):
        tampered = copy.deepcopy(self.base_cert)
        # Shift a curve's placement in kt_r01_overlap_bridge away from K_{h_cert} placement
        tampered['kt_r01_overlap_bridge']['placements'][0]['translation'] = ['5/1', '5/1']
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_kt_bridge_union_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['overlap_certificate']['union_area'] = '99/100'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_kt_bridge_multiscale_boxes(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['multiscale_clustering']['occupied_coarse_boxes'] += 1
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_saved_reference_replay_receipt_verifies(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_ADS_R02_REFERENCE_REPLAY.json'
        self.assertTrue(receipt_path.is_file(), 'missing ADS-R02 reference replay receipt')
        data = json.loads(receipt_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-ads-r02-reference-replay-v1')
        self.assertEqual(len(data['profiles']), 3)
        for p in data['profiles']:
            res = checker.verify(p['certificate'])
            self.assertTrue(res.accepted, f"{p['id']}: {res.detail}")

    def test_ads_r01_reference_package_intact_in_repo(self):
        r01_root = ROOT / 'research/AGPM_Moser_Anchor_Depth_R01_20261123'
        self.assertTrue((r01_root / 'code/verify_package.py').is_file())
        self.assertTrue((r01_root / 'code/check_r01.py').is_file())
        # The public edition withholds papers (see PUBLIC_EDITION.md at the repository root).
        public_edition = (ROOT.parent / 'PUBLIC_EDITION.md').is_file()
        self.assertTrue(public_edition or (r01_root / 'paper/AGPM_Moser_Anchor_Depth_Critical_Sections_R01_20261123.md').is_file())


if __name__ == '__main__':
    unittest.main()
