"""Unit & tamper-rejection tests for Gemini Cross-Review R04 Reply Pack."""
from __future__ import annotations

import copy
from hashlib import sha256
import json
from pathlib import Path
import unittest

import verify_fbe_r04_crossreview as verifier

ROOT = Path(__file__).resolve().parent


class TestFbeR04CrossReviewReply(unittest.TestCase):
    def test_reply_pack_passes_independent_zero_float_verifier(self):
        out = verifier.verify_pack(ROOT)
        self.assertEqual(out['status'], 'PASS')
        self.assertEqual(out['claim_a_verdict'], 'ACCEPT')
        self.assertEqual(out['claim_b_verdict'], 'ACCEPT')
        self.assertEqual(out['claim_a_recheck']['leaf_count'], 39)
        self.assertTrue(out['claim_a_recheck']['strictly_above_1_over_6000'])
        self.assertTrue(out['strictly_tightens_beta_F21_below_frozen19'])
        self.assertEqual(out['verified_exact_kkt_pillars'], ['UnitSeg', 'V_t1_3'])

    def test_reject_missing_farkas_leaf(self):
        data = json.loads((ROOT / 'FBE_R04_CROSSREVIEW_BUNDLE.json').read_text('utf-8'))
        uc = copy.deepcopy(data['claim_a_39leaf_unsat_vs_fbe_r03'])
        uc['leaves'].pop()
        eta = next(c for c in data['curve_suite_21'] if c['curve_id'] == 'ShoulderArchPerturb4_217_85_21_177')
        wverts = [(verifier.Q(p[0]), verifier.Q(p[1])) for p in eta['vertices']]
        with self.assertRaises(AssertionError):
            verifier.verify_farkas_39(uc, wverts)

    def test_manifest_sha256_intact(self):
        lines = (ROOT / 'MANIFEST.sha256').read_text('utf-8').strip().splitlines()
        self.assertGreaterEqual(len(lines), 4)
        for line in lines:
            expected_hex, rel = line.split('  ', 1)
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hex, f'SHA-256 mismatch for {rel}')


if __name__ == '__main__':
    unittest.main()
