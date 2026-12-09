"""Unit & tamper-rejection tests for 100% Self-Contained FBE-R03 Reply Pack."""
from __future__ import annotations

import copy
from hashlib import sha256
import json
from pathlib import Path
import unittest

import verify_fbe_r03_selfcontained as verifier

ROOT = Path(__file__).resolve().parent


class TestFbeR03SelfContainedReply(unittest.TestCase):
    def test_selfcontained_pack_passes_zero_float_verifier(self):
        out = verifier.verify_pack(ROOT)
        self.assertEqual(out['status'], 'PASS')
        self.assertEqual(out['verified_curves'], 19)
        self.assertEqual(out['verified_distinct_pairs'], 171)
        self.assertEqual(out['all_o2_farkas_unsat_vs_fbe_r02']['leaf_count'], 35)
        self.assertTrue(out['all_o2_farkas_unsat_vs_fbe_r02']['strictly_above_1_over_3000'])
        self.assertTrue(out['strictly_below_archimedes_223_over_852'])
        self.assertEqual(out['verified_exact_kkt_pillars'], ['UnitSeg', 'V_t1_3', 'V_eq_97_56'])

    def test_reject_missing_farkas_leaf(self):
        data = json.loads((ROOT / 'FBE_R03_SELFCONTAINED_BUNDLE.json').read_text('utf-8'))
        uc = copy.deepcopy(data['all_o2_farkas_unsat_vs_fbe_r02'])
        uc['leaves'].pop()
        sa = next(c for c in data['curve_suite_19'] if c['curve_id'] == 'ShoulderArch4_11_25')
        wverts = [(verifier.Q(p[0]), verifier.Q(p[1])) for p in sa['vertices']]
        with self.assertRaises(AssertionError):
            verifier.verify_farkas_unsat(uc, wverts)

    def test_manifest_sha256_intact(self):
        lines = (ROOT / 'MANIFEST.sha256').read_text('utf-8').strip().splitlines()
        self.assertGreaterEqual(len(lines), 4)
        for line in lines:
            expected_hex, rel = line.split('  ', 1)
            actual = sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected_hex, f'SHA-256 mismatch for {rel}')


if __name__ == '__main__':
    unittest.main()
