"""Integration & adversarial tamper-rejection tests for AGPM x Moser KT-R01."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_kt_r01_checker as checker
from eml_t2a.agpm import moser_kt_r01_prover as prover


class TestMoserKtR01IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_cert = prover.produce({
            'case_id': 'v_fan_4_delta_1_16',
            'family_mode': 'v_fan_4',
            'delta': '1/16',
            'rho': '1/4',
            'samples_per_segment': 4,
        })

    def test_checker_module_isolation_never_imports_core_or_prover(self):
        import ast

        src = (ROOT / 'src/eml_t2a/agpm/moser_kt_r01_checker.py').read_text('utf-8')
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
        for forbidden in ('moser_kt_r01_core', 'moser_kt_r01_prover'):
            self.assertFalse(
                any(forbidden in name for name in imported),
                f'checker imported forbidden module {forbidden}: {imported}',
            )

    def test_valid_certificate_accepted(self):
        res = checker.verify(self.base_cert)
        self.assertTrue(res.accepted, res.detail)
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_KT_R01')

    def test_reject_overclaimed_guards(self):
        for forbidden_guard in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][forbidden_guard] = True
            res = checker.verify(tampered)
            self.assertFalse(res.accepted, f'checker failed to reject promoted {forbidden_guard}')

    def test_reject_non_unit_arc_length(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['family']['curves'][0]['lengths'] = ['1/2', '3/4']
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_congruent_duplicate_curve(self):
        tampered = copy.deepcopy(self.base_cert)
        dup = copy.deepcopy(tampered['family']['curves'][2])
        dup['curve_id'] = 'V_t1_injected_dup'
        dup['turn_params'] = ['-1/1']
        # Recompute vertices for -1 turn: (0,0)->(1/2,0)->(1/2,-1/2)
        dup['vertices'] = [['0/1', '0/1'], ['1/2', '0/1'], ['1/2', '-1/2']]
        tampered['family']['curves'].append(dup)
        tampered['family']['unique_count'] += 1
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_inner_box_violating_euclidean_delta_bound(self):
        tampered = copy.deepcopy(self.base_cert)
        # Set half_side = delta (so 2*h^2 = 2*delta^2 > delta^2 -> outside Euclidean disk!)
        delta_s = tampered['scenarios'][0]['delta']
        tampered['scenarios'][0]['half_side'] = delta_s
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_box_center_off_segment(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['scenarios'][0]['placements'][0]['inner_boxes'][0]['center'] = ['9/1', '9/1']
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_overlap_union_area(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['scenarios'][0]['overlap_certificate']['union_area'] = '99/100'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_excised_cs_bound(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['scenarios'][0]['apex_excised_weighted_cs']['cs_lower_bound'] = '1/1'
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_false_endpoint_separation_claim(self):
        tampered = copy.deepcopy(self.base_cert)
        # Inject an unseparated pair as separated
        unsep = tampered['se2_universal_endpoint_separation']['unseparated_pairs']
        self.assertTrue(len(unsep) >= 1)
        c1, c2 = unsep[0]
        cmap = {c['curve_id']: c['signature']['endpoint_dist_sq'] for c in tampered['family']['curves']}
        tampered['se2_universal_endpoint_separation']['separated_pairs'].append({
            'pair': [c1, c2],
            'd1_sq': cmap[c1],
            'd2_sq': cmap[c2],
            'gap': tampered['se2_universal_endpoint_separation']['gap_2delta'],
        })
        tampered['se2_universal_endpoint_separation']['separated_count'] += 1
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_reject_tampered_multiscale_clustering_count(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['scenarios'][0]['multiscale_clustering']['occupied_coarse_boxes'] += 1
        res = checker.verify(tampered)
        self.assertFalse(res.accepted)

    def test_saved_reference_replay_receipt_verifies(self):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_KT_R01_REFERENCE_REPLAY.json'
        self.assertTrue(receipt_path.is_file(), 'missing reference replay receipt')
        data = json.loads(receipt_path.read_text('utf-8'))
        self.assertEqual(data['schema'], 'agpm-moser-kt-r01-reference-replay-v1')
        self.assertEqual(len(data['profiles']), 3)
        for p in data['profiles']:
            res = checker.verify(p['certificate'])
            self.assertTrue(res.accepted, f"{p['id']}: {res.detail}")

    def test_r00_reference_package_intact_in_repo(self):
        r00_root = ROOT / 'research/AGPM_Moser_Kakeya_Transfer_R00_20261123'
        self.assertTrue((r00_root / 'meta/verify_package.py').is_file())
        self.assertTrue((r00_root / 'certificates/overlap_certificate.json').is_file())


if __name__ == '__main__':
    unittest.main()
