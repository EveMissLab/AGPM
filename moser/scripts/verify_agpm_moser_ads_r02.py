"""Independent ADS-R02 replay verifier. Never imports core or prover."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_ads_r02_checker import verify, digest


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    data = json.loads((repo / 'evidence/AGPM_MOSER_ADS_R02_REFERENCE_REPLAY.json').read_text('utf-8'))
    if (
        type(data) is not dict
        or data.get('schema') != 'agpm-moser-ads-r02-reference-replay-v1'
        or data.get('unconditional_all_W1_universality_at_h_cert_proved') is not False
        or data.get('approximation_completeness_for_alpha_conv_proved') is not False
        or data.get('moser_global_optimum_proved') is not False
        or data.get('lean_coq_checked') is not False
    ):
        raise RuntimeError('ADS-R02 top-level receipt malformed or overclaimed')

    profiles = data['profiles']
    if not isinstance(profiles, list) or len(profiles) != 3:
        raise RuntimeError('ADS-R02 expected 3 profiles')

    for entry in profiles:
        res = verify(entry['certificate'])
        if not res.accepted:
            raise RuntimeError(f"ADS-R02 rejected profile {entry['id']}: {res.detail}")
        if entry['check'] != {'accepted': True, 'verdict': res.verdict, 'detail': res.detail}:
            raise RuntimeError(f"ADS-R02 saved verdict mismatch for {entry['id']}")

    print('RECEIPT_SHA256:', digest(data))
    print(f'RESULT: PASS | ADS-R02 independently verified {len(profiles)} exact rational profiles; global universality/alpha_conv/Moser optimum OPEN')
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
