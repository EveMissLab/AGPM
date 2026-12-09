"""Offline exact SNAIL-R01 reference producer and independent check runner."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_snail_r01_prover import produce
from eml_t2a.agpm.moser_snail_r01_core import canonical, digest, GUARDS
from eml_t2a.agpm.moser_snail_r01_checker import verify

FORMAL_SOURCE_PATHS = (
    'docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R04_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_SNAIL_R01_FORMAL_SOURCE_2026-11-23.md',
)


def _source_sha256_ledger(repo: Path) -> dict[str, str | None]:
    ledger: dict[str, str | None] = {}
    for rel in FORMAL_SOURCE_PATHS:
        p = repo / rel
        ledger[rel] = sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    return ledger


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    cert = produce()
    verdict = verify(cert)
    if not verdict.accepted:
        raise RuntimeError(f'SNAIL-R01 independent verification failed: {verdict.detail}')

    for uc in cert['r00_snail_all_se2_unsat_certificates']:
        print(
            f"UNSAT_CERT: {uc['mode']:<18} | outer_grid_cells={uc['outer_grid']['occupied_count']} "
            f"(area={uc['outer_grid']['outer_grid_area_exact']}) | "
            f"pruned_quadtree_leaves={uc['total_pruned_quadtree_leaves']} | status=ALL_SE2_UNSAT"
        )
    w15 = cert['w_rat_15_curve_exact_certificate']
    print(
        f"W_RAT_15:   h_cert_grid_ub={w15['h_cert_grid_ub_gamma_15']} | "
        f"area_h_cert={w15['area_at_h_cert']} | lt_11_42={w15['strictly_below_11_over_42']} | curves=15/15"
    )

    receipt = {
        'schema': 'agpm-moser-snail-r01-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_ads_r04_schema': 'agpm-moser-ads-r04-asymmetric-wetzel-sector-sections-v1',
        'certificate': cert,
        'check': {
            'accepted': True,
            'verdict': verdict.verdict,
            'detail': verdict.detail,
        },
        'guards': dict(GUARDS),
        'single_fold_snail_globally_optimal_proved': False,
        'snail_universality_over_all_W1_proved': False,
        'nonconvex_moser_global_optimum_proved': False,
        'convex_moser_global_optimum_proved': False,
        'unique_moser_shape_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_SNAIL_R01_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-snail-r01-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'source_sha256_ledger': _source_sha256_ledger(repo),
        'unsat_summary': [
            {
                'mode': uc['mode'],
                'counterexample_curve_id': uc['counterexample_curve_id'],
                'outer_grid_cells': uc['outer_grid']['occupied_count'],
                'outer_grid_area_exact': uc['outer_grid']['outer_grid_area_exact'],
                'total_pruned_quadtree_leaves': uc['total_pruned_quadtree_leaves'],
            }
            for uc in cert['r00_snail_all_se2_unsat_certificates']
        ],
        'w_rat_15_summary': {
            'h_cert_grid_ub_gamma_15': w15['h_cert_grid_ub_gamma_15'],
            'area_at_h_cert': w15['area_at_h_cert'],
            'area_W_rat_exact': w15['area_W_rat_exact'],
            'strictly_below_11_over_42': w15['strictly_below_11_over_42'],
        },
        'fair_budget_numerical_benchmark': cert['fair_budget_numerical_benchmark'],
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_SNAIL_R01_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | SNAIL-R01 exact rational all-SE(2) UNSAT & 15-curve W_rat certificates verified; global optimality/universality/Lean OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
