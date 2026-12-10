"""Integration & adversarial tamper-rejection tests for AGPM x Moser ADS-R03."""
from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_ads_r03_checker as checker
from eml_t2a.agpm import moser_ads_r03_prover as prover


class TestMoserAdsR03IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce({
            'case_id': 'r_univ_narrow_delta_1_16',
            'family_preset': 'r_univ_5_12_13_narrow',
            'delta': '1/16',
            'rho': '1/8',
            'samples_per_segment': 4,
        })

    def test_checker_module_isolation_never_imports_any_core_or_prover(self):
        src = (ROOT / 'src/eml_t2a/agpm/moser_ads_r03_checker.py').read_text('utf-8')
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
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_ADS_R03')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            res = checker.verify(tampered)
            self.assertFalse(res.accepted, f'checker failed to reject promoted {forbidden_guard}')

    def test_reject_tampered_r02_anchor_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['r02_baseline']['anchor_T_area'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_unsafe_archimedes_pi_lower_bound(self):
        tampered = copy.deepcopy(self.base_cert)
        # Claim pi > 4 to illegally shrink R_univ
        tampered['unconditional_r_univ_cover']['pi_lower_bound_archimedes'] = '4/1'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_fake_r_univ_smaller_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['unconditional_r_univ_cover']['r_univ_area_exact'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_inflated_route_a_forcing_bound(self):
        tampered = copy.deepcopy(self.base_cert)
        # Inflate Broadworm4 bound from 219/1000 to 1/4 = 250/1000 (violates w_min^2 >= (1/2)^2!)
        tampered['route_a_global_exclusion']['forcing_ladder'][-1]['certified_w_min_lb'] = '1/2'
        tampered['route_a_global_exclusion']['forcing_ladder'][-1]['certified_beta_lb'] = '1/4'
        tampered['route_a_global_exclusion']['sharpest_unconditional_beta_lb'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_route_a_contradiction_certificate(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['route_a_global_exclusion']['contradiction_certificates_r02_2'][0]['competitor_area_ub'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_route_b_global_constant(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['route_b_escape_length_duality']['global_constant_c_lb'] = '1/4'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_h_lb_strict(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['unconditional_interior_depth_bound']['h_lb_strict'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_fake_lower_h_cert_violating_halfplane(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['critical_section_12_curve_suite']['h_cert_gamma'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_divergent_placement(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['placements'][0]['translation'] = ['3/1', '3/1']
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_kt_bridge_union_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['kt_r01_overlap_bridge']['overlap_certificate']['union_area'] = '9/10'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_saved_reference_replay_receipt_verifies(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_ADS_R03_REFERENCE_REPLAY.json'
        self.assertTrue(receipt_path.is_file(), 'missing ADS-R03 reference replay receipt')
        data = json.loads(receipt_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-ads-r03-reference-replay-v1')
        self.assertEqual(len(data['profiles']), 3)
        for p in data['profiles']:
            res = checker.verify(p['certificate'])
            self.assertTrue(res.accepted, f"{p['id']}: {res.detail}")

    def test_r02_reference_package_intact_in_repo(self):
        r02_root = ROOT / 'research/AGPM_Moser_Anchor_Depth_R02_20261123'
        self.assertTrue((r02_root / 'code/verify_package.py').is_file())
        self.assertTrue((r02_root / 'code/exact_geometry.py').is_file())
        self.assertTrue((r02_root / 'certificates/r02_exact_examples.json').is_file())
        # The public edition withholds release archives (see PUBLIC_EDITION.md at the repository root).
        public_edition = (ROOT.parent / 'PUBLIC_EDITION.md').is_file()
        self.assertTrue(public_edition or (r02_root / 'parents/AGPM_Moser_Anchor_Depth_R01_20261123.zip').is_file())


if __name__ == '__main__':
    unittest.main()
