"""Offline exact KT-R01 reference producer and independent check runner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_kt_r01_prover import produce
from eml_t2a.agpm.moser_kt_r01_core import canonical, digest, GUARDS
from eml_t2a.agpm.moser_kt_r01_checker import verify


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    fixtures = json.loads((repo / 'examples/agpm_moser_kt_r01_cases.json').read_text('utf-8'))
    if type(fixtures) is not dict or fixtures.get('schema') != 'agpm-moser-kt-r01-cases-v1':
        raise RuntimeError('malformed KT-R01 cases fixture')

    profiles = []
    smoke_rows = []
    for spec in fixtures['cases']:
        cert = produce(spec)
        verdict = verify(cert)
        if not verdict.accepted:
            raise RuntimeError(f'KT-R01 independent verification failed on {spec["case_id"]}: {verdict.detail}')
        profiles.append({
            'id': spec['case_id'],
            'certificate': cert,
            'check': {
                'accepted': True,
                'verdict': verdict.verdict,
                'detail': verdict.detail,
            },
        })
        sc0 = cert['scenarios'][0]
        oc0 = sc0['overlap_certificate']
        ex0 = sc0['apex_excised_weighted_cs']
        smoke_rows.append({
            'case_id': spec['case_id'],
            'unique_curves': cert['family']['unique_count'],
            'separated_endpoint_pairs': (
                f"{cert['se2_universal_endpoint_separation']['separated_count']}/"
                f"{cert['se2_universal_endpoint_separation']['total_pairs']}"
            ),
            'arm0_union_area': oc0['union_area'],
            'arm0_unweighted_cs': oc0['cs_lower_bound'],
            'arm0_excised_cs': ex0['cs_lower_bound'] if ex0 else None,
            'arm0_excised_gain_ratio': ex0['cs_gain_ratio_over_unweighted'] if ex0 else None,
        })
        print(
            f"PROFILE: {spec['case_id']} | curves={cert['family']['unique_count']} | "
            f"sep={smoke_rows[-1]['separated_endpoint_pairs']} | "
            f"U={oc0['union_area']} | CS={oc0['cs_lower_bound']} | "
            f"CS_excised={ex0['cs_lower_bound']} (gain={ex0['cs_gain_ratio_over_unweighted']})"
        )

    receipt = {
        'schema': 'agpm-moser-kt-r01-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'profiles': profiles,
        'guards': dict(GUARDS),
        'universal_all_se2_n_overlap_bound_kt_r00_7_proved': False,
        'new_unconditional_moser_area_lower_bound_kt_r00_8_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_KT_R01_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-kt-r01-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'profiles': smoke_rows,
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_KT_R01_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | KT-R01 exact rational Kakeya-Moser transfer certificates verified; KT-R00.7/8/9 remain OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
