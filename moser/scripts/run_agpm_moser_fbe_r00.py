"""Run FBE-R00 continuous evolutionary free-boundary equilibrium experiment and verify snapshot."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_fbe_r00_engine import run_fbe_experiment, canonical, digest, GUARDS
from eml_t2a.agpm.moser_fbe_r00_checker import verify

FORMAL_SOURCE_PATHS = (
    'docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R04_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_SNAIL_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R00_FORMAL_SOURCE_2026-11-23.md',
)


def _source_sha256_ledger(repo: Path) -> dict[str, str | None]:
    ledger: dict[str, str | None] = {}
    for rel in FORMAL_SOURCE_PATHS:
        p = repo / rel
        ledger[rel] = sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    return ledger


def run(repo_root: str | None = None, rounds: int = 7) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    fig_dir = repo / 'evidence/figures'
    cert = run_fbe_experiment(evolutionary_rounds=rounds, seed=20261123, fig_dir=fig_dir)
    # Normalize figure paths to repo-relative POSIX strings for portability
    cert['rendered_figures'] = [
        Path(p).resolve().relative_to(repo).as_posix()
        for p in cert['rendered_figures']
    ]
    verdict = verify(cert)
    if not verdict.accepted:
        raise RuntimeError(f'FBE-R00 independent verification failed: {verdict.detail}')

    for row in cert['cutting_plane_trajectory']:
        print(
            f"ROUND {row['round']:2d} | active={row['active_curves']:2d} | "
            f"added={str(row['added_adversary']):<24} ({row['source']:<20}) | "
            f"viol={str(row['worst_evolved_escape_violation']):<9} | "
            f"A(K_eq)={row['area_K_eq']:.6f} | verts={row['vertex_count']:2d} | asym={row['central_asymmetry_index']:.4f}"
        )
    summ = cert['converged_numerical_summary']
    snap = cert['exact_rationalized_snapshot']
    print(
        f"CONVERGED: A(K_eq)={summ['final_area_K_eq']:.6f} (exact_snap={snap['hull_area_exact']} ~ {snap['hull_area_decimal_approx']}) | "
        f"W={summ['final_width_x']:.4f}, H={summ['final_height_y']:.4f} | asym={summ['spontaneous_central_asymmetry_index']:.5f} | "
        f"pillars={summ['locked_pillar_count']}/{summ['active_curve_count']} | "
        f"post_pool_esc={summ['post_convergence_structured_pool_escapers']} | "
        f"fresh_evo_viol={summ['post_convergence_fresh_evolutionary_escape_violation']:.6f}"
    )

    receipt = {
        'schema': 'agpm-moser-fbe-r00-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_snail_r01_schema': 'agpm-moser-snail-r01-hypothesis-audit-and-unsat-v1',
        'certificate': cert,
        'check': {
            'accepted': True,
            'verdict': verdict.verdict,
            'detail': verdict.detail,
        },
        'guards': dict(GUARDS),
        'all_W1_universality_proved': False,
        'exact_moser_convex_constant_alpha_c_solved': False,
        'equality_shape_rigidity_unique_moser_cover_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_FBE_R00_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-fbe-r00-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'source_sha256_ledger': _source_sha256_ledger(repo),
        'converged_numerical_summary': summ,
        'exact_rationalized_snapshot_summary': {
            'active_curve_count': snap['active_curve_count'],
            'hull_vertex_count': snap['hull_vertex_count'],
            'hull_area_exact': snap['hull_area_exact'],
            'hull_area_decimal_approx': snap['hull_area_decimal_approx'],
        },
        'rendered_figures': cert['rendered_figures'],
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_FBE_R00_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | FBE-R00 evolutionary free-boundary equilibrium & exact rational snapshot verified; all-W1 / alpha_c / rigidity / Lean OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    ap.add_argument('--rounds', type=int, default=7)
    args = ap.parse_args()
    run(args.repo_root, rounds=args.rounds)
