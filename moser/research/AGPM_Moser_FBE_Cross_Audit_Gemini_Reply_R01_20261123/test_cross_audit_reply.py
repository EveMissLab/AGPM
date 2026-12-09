"""Independent unit & tamper-rejection tests for Gemini Cross-Review Reply Pack R01."""
from __future__ import annotations

import copy
from hashlib import sha256
import json
from pathlib import Path
import unittest

import verify_cross_audit_independent as verifier

ROOT = Path(__file__).resolve().parent


class TestGeminiCrossReviewReplyR01(unittest.TestCase):
    def test_reply_pack_passes_independent_exact_verifier(self):
        out = verifier.verify_reply_pack(ROOT)
        self.assertEqual(out['status'], 'PASS')
        self.assertEqual(out['fbe_r00_cross_audit_recheck']['leaf_count'], 27)
        self.assertEqual(out['fbe_r01_extension_check']['leaf_count'], 23)
        self.assertTrue(out['fbe_r00_cross_audit_recheck']['strictly_above_1_over_3000'])
        self.assertTrue(out['fbe_r01_extension_check']['strictly_above_1_over_3000'])
        self.assertTrue(out['fbe_r02_strictly_below_11_over_42'])

    def test_reject_missing_leaf_in_farkas_certificate(self):
        recheck = json.loads((ROOT / 'CERTIFICATE_RECHECK.json').read_text('utf-8'))
        worm_v = verifier.reconstruct_crossaudit4()
        h_r00 = [(verifier.parse_q(p[0]), verifier.parse_q(p[1])) for p in recheck['fbe_r00_ksnap_verification']['hull_vertices_exact']]
        leaves = copy.deepcopy(recheck['fbe_r00_ksnap_verification']['leaves'])
        leaves.pop()
        with self.assertRaises(AssertionError):
            verifier.verify_o2_farkas_leaves(h_r00, worm_v, leaves)

    def test_reject_tampered_facet_in_farkas_leaf(self):
        recheck = json.loads((ROOT / 'CERTIFICATE_RECHECK.json').read_text('utf-8'))
        worm_v = verifier.reconstruct_crossaudit4()
        h_r01 = [(verifier.parse_q(p[0]), verifier.parse_q(p[1])) for p in recheck['fbe_r01_kfbe_verification']['hull_vertices_exact']]
        leaves = copy.deepcopy(recheck['fbe_r01_kfbe_verification']['leaves'])
        leaves[0]['facets'][0] = 0
        with self.assertRaises(AssertionError):
            verifier.verify_o2_farkas_leaves(h_r01, worm_v, leaves)

    def test_manifest_sha256_matches_all_files(self):
        manifest = (ROOT / 'MANIFEST.sha256').read_text('utf-8').strip().splitlines()
        self.assertGreaterEqual(len(manifest), 6)
        for line in manifest:
            expected_hex, rel = line.split('  ', 1)
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hex, f'SHA-256 mismatch for {rel}')


if __name__ == '__main__':
    unittest.main()
