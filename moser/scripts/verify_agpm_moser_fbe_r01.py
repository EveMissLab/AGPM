"""Independent FBE-R01 replay verifier. Pure stdlib, zero floats; never imports core or prover."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_fbe_r01_checker import verify, digest


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    data = json.loads((repo / 'evidence/AGPM_MOSER_FBE_R01_REFERENCE_REPLAY.json').read_text('utf-8'))
    if (
        type(data) is not dict
        or data.get('schema') != 'agpm-moser-fbe-r01-reference-replay-v1'
        or data.get('all_W1_universality_of_K_fbe_proved') is not False
        or data.get('exact_moser_convex_constant_alpha_c_solved') is not False
        or data.get('equality_shape_rigidity_unique_moser_cover_proved') is not False
        or data.get('lean_coq_checked') is not False
    ):
        raise RuntimeError('FBE-R01 top-level receipt malformed or overclaimed')

    res = verify(data['certificate'])
    if not res.accepted:
        raise RuntimeError(f'FBE-R01 rejected certificate: {res.detail}')
    if data['check'] != {'accepted': True, 'verdict': res.verdict, 'detail': res.detail}:
        raise RuntimeError('FBE-R01 saved verdict mismatch')

    print('RECEIPT_SHA256:', digest(data))
    print(
        'RESULT: PASS | FBE-R01 independently verified exact rational 15-curve free-boundary hull, '
        'spontaneous asymmetry, Fraction(0,1) KKT force-torque equilibrium, and KT-R01 bridge; '
        'all-W1 universality, exact alpha_c, shape rigidity, Lean OPEN'
    )
    return data


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
