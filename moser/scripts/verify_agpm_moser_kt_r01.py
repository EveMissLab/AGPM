"""Independent KT-R01 replay verifier. Never imports core or prover."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_kt_r01_checker import verify, digest


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    data = json.loads((repo / 'evidence/AGPM_MOSER_KT_R01_REFERENCE_REPLAY.json').read_text('utf-8'))
    if (
        type(data) is not dict
        or data.get('schema') != 'agpm-moser-kt-r01-reference-replay-v1'
        or data.get('universal_all_se2_n_overlap_bound_kt_r00_7_proved') is not False
        or data.get('new_unconditional_moser_area_lower_bound_kt_r00_8_proved') is not False
        or data.get('lean_coq_checked') is not False
    ):
        raise RuntimeError('KT-R01 top-level receipt malformed or overclaimed')

    profiles = data['profiles']
    if not isinstance(profiles, list) or len(profiles) != 3:
        raise RuntimeError('KT-R01 expected 3 profiles')

    for entry in profiles:
        res = verify(entry['certificate'])
        if not res.accepted:
            raise RuntimeError(f"KT-R01 rejected profile {entry['id']}: {res.detail}")
        if entry['check'] != {'accepted': True, 'verdict': res.verdict, 'detail': res.detail}:
            raise RuntimeError(f"KT-R01 saved verdict mismatch for {entry['id']}")

    print('RECEIPT_SHA256:', digest(data))
    print(f'RESULT: PASS | KT-R01 independently verified {len(profiles)} exact rational profiles; KT-R00.7/8/9 OPEN')
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
