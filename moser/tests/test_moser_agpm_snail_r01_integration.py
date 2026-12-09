"""Integration & adversarial tamper-rejection tests for AGPM x Moser SNAIL-R01."""
from __future__ import annotations

import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm import moser_snail_r01_checker as checker


class TestMoserSnailR01IntegrationAndAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        receipt_path = ROOT / 'evidence/AGPM_MOSER_SNAIL_R01_REFERENCE_REPLAY.json'
        cls.receipt_data = json.loads(receipt_path.read_text('utf-8'))
        cls.base_cert = cls.receipt_data['certificate']

    def test_saved_reference_replay_and_dual_hash_ledger_verify(self):
        smoke_path = ROOT / 'evidence/AGPM_MOSER_SNAIL_R01_LOCAL_SMOKE_SUMMARY.json'
        smoke = json.loads(smoke_path.read_text('utf-8'))
        self.assertEqual(smoke['receipt_sha256'], checker.digest(self.receipt_data))
        res = checker.verify(self.base_cert)
        self.assertTrue(res.accepted, res.detail)
        self.assertEqual(res.verdict, 'VERIFIED_EXACT_RATIONAL_SNAIL_R01')
        ledger = smoke['source_sha256_ledger']
        self.assertEqual(len(ledger), 5)
        for rel, expected_hash in ledger.items():
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hash, f'source_sha256 mismatch for {rel}')

    def test_reject_overclaimed_guards(self):
        for g in checker.REQUIRED_FALSE_GUARDS:
            tampered = copy.deepcopy(self.base_cert)
            tampered['guards'][g] = True
            self.assertFalse(checker.verify(tampered).accepted, f'failed to reject promoted {g}')

    def test_reject_quadtree_gap_missing_leaf(self):
        tampered = copy.deepcopy(self.base_cert)
        sl0 = tampered['r00_snail_all_se2_unsat_certificates'][0]['angle_slices'][0]
        sl0['quadtree_leaves'].pop()
        sl0['leaf_count'] -= 1
        tampered['r00_snail_all_se2_unsat_certificates'][0]['total_pruned_quadtree_leaves'] -= 1
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_quadtree_overlapping_leaves(self):
        tampered = copy.deepcopy(self.base_cert)
        sl0 = tampered['r00_snail_all_se2_unsat_certificates'][0]['angle_slices'][0]
        # Replace two leaves with a duplicate leaf to create overlap
        sl0['quadtree_leaves'].append(sl0['quadtree_leaves'][0][:])
        sl0['leaf_count'] += 1
        tampered['r00_snail_all_se2_unsat_certificates'][0]['total_pruned_quadtree_leaves'] += 1
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_incomplete_angle_slice_coverage(self):
        tampered = copy.deepcopy(self.base_cert)
        uc = tampered['r00_snail_all_se2_unsat_certificates'][0]
        uc['angle_slices'].pop()
        uc['angle_slice_count'] -= 1
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_unsat_witness_vertex(self):
        tampered = copy.deepcopy(self.base_cert)
        # Flip witness vertex on deepest leaf (near boundary) to opposite vertex (often inside outer grid!)
        # Or shrink outer grid slightly? Even cleaner: add an occupied cell right on top of the witness vertex!
        uc = tampered['r00_snail_all_se2_unsat_certificates'][0]
        sl0 = uc['angle_slices'][0]
        d, qx, qy, w_idx = sl0['quadtree_leaves'][0]
        # Set witness_v to an invalid index 9 -> must be rejected
        sl0['quadtree_leaves'][0][3] = 9
        self.assertFalse(checker.verify(tampered).accepted)

    def test_reject_tampered_w_rat_15_curve_h_cert(self):
        tampered = copy.deepcopy(self.base_cert)
        tampered['w_rat_15_curve_exact_certificate']['h_cert_grid_ub_gamma_15'] = '1/2'
        self.assertFalse(checker.verify(tampered).accepted)

    def test_snail_r00_handoff_package_intact_in_repo(self):
        r00_root = ROOT / 'research/AGPM_Moser_Snail_Handoff_R00_20261123'
        self.assertTrue((r00_root / 'MANIFEST.sha256').is_file())
        self.assertTrue((r00_root / 'src/snail_probe.py').is_file())
        self.assertTrue((r00_root / 'src/verify_release.py').is_file())


if __name__ == '__main__':
    unittest.main()
