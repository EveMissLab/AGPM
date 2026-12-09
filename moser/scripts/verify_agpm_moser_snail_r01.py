"""Independent SNAIL-R01 replay verifier. Pure stdlib; never imports core, prover, shapely, or numpy."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_snail_r01_checker import verify, digest


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    data = json.loads((repo / 'evidence/AGPM_MOSER_SNAIL_R01_REFERENCE_REPLAY.json').read_text('utf-8'))
    if (
        type(data) is not dict
        or data.get('schema') != 'agpm-moser-snail-r01-reference-replay-v1'
        or data.get('single_fold_snail_globally_optimal_proved') is not False
        or data.get('snail_universality_over_all_W1_proved') is not False
        or data.get('nonconvex_moser_global_optimum_proved') is not False
        or data.get('convex_moser_global_optimum_proved') is not False
        or data.get('unique_moser_shape_proved') is not False
        or data.get('lean_coq_checked') is not False
    ):
        raise RuntimeError('SNAIL-R01 top-level receipt malformed or overclaimed')

    res = verify(data['certificate'])
    if not res.accepted:
        raise RuntimeError(f'SNAIL-R01 rejected certificate: {res.detail}')
    if data['check'] != {'accepted': True, 'verdict': res.verdict, 'detail': res.detail}:
        raise RuntimeError('SNAIL-R01 saved verdict mismatch')

    print('RECEIPT_SHA256:', digest(data))
    print(f'RESULT: PASS | SNAIL-R01 independently verified ({res.detail})')
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
