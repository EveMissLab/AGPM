"""Offline exact ADS-R04 reference producer and independent check runner.

Explicitly tracks BOTH receipt_sha256 (canonical JSON replay digest) AND
source_sha256_ledger (raw-byte SHA-256 of formal Markdown sources) in
LOCAL_SMOKE_SUMMARY.json per EML-AGPM-MOSER-CLOUD-AUDIT-R00.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_ads_r04_prover import produce
from eml_t2a.agpm.moser_ads_r04_core import canonical, digest, GUARDS
from eml_t2a.agpm.moser_ads_r04_checker import verify

FORMAL_SOURCE_PATHS = (
    'docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R04_FORMAL_SOURCE_2026-11-23.md',
)


def _source_sha256_ledger(repo: Path) -> dict[str, str | None]:
    ledger: dict[str, str | None] = {}
    for rel in FORMAL_SOURCE_PATHS:
        p = repo / rel
        ledger[rel] = sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    return ledger


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    fixtures = json.loads((repo / 'examples/agpm_moser_ads_r04_cases.json').read_text('utf-8'))
    if type(fixtures) is not dict or fixtures.get('schema') != 'agpm-moser-ads-r04-cases-v1':
        raise RuntimeError('malformed ADS-R04 cases fixture')

    profiles = []
    smoke_rows = []
    for spec in fixtures['cases']:
        cert = produce(spec)
        verdict = verify(cert)
        if not verdict.accepted:
            raise RuntimeError(f'ADS-R04 independent verification failed on {spec["case_id"]}: {verdict.detail}')
        profiles.append({
            'id': spec['case_id'],
            'certificate': cert,
            'check': {
                'accepted': True,
                'verdict': verdict.verdict,
                'detail': verdict.detail,
            },
        })
        l1 = cert['quantifier_layer_1_unconditional_h_lb']
        l2 = cert['quantifier_layer_2_finite_suite_grid_ub']
        wc = cert['wetzel_sector_circumscriber']
        oc = cert['kt_r01_overlap_bridge']['overlap_certificate']
        ms = cert['kt_r01_overlap_bridge']['multiscale_clustering']
        smoke_rows.append({
            'case_id': spec['case_id'],
            'family_preset': spec['family_preset'],
            'curve_count': cert['curve_suite']['count'],
            'area_W_rat_exact': wc['area_W_rat_exact'],
            'W_rat_beats_11_over_42': wc['strictly_beats_audit_11_over_42_barrier'],
            'h_lb_unconditional_area_exclusion': l1['h_lb_unconditional_area_exclusion'],
            'area_at_h_lb_exact': l1['area_at_h_lb_exact'],
            'h_cert_grid_ub_gamma_12': l2['h_cert_grid_ub_gamma_12'],
            'binding_curves': l2['binding_curves'],
            'area_at_h_cert': l2['area_at_h_cert'],
            'area_at_h_cert_below_11_over_42': l2['strictly_below_11_over_42'],
            'kt_bridge_union_area': oc['union_area'],
            'kt_bridge_cs_lower_bound': oc['cs_lower_bound'],
            'kt_bridge_occupied_coarse_boxes': ms['occupied_coarse_boxes'],
        })
        print(
            f"PROFILE: {spec['case_id']} | preset={spec['family_preset']} | "
            f"h_lb={l1['h_lb_unconditional_area_exclusion']} < h_cert_grid_ub={l2['h_cert_grid_ub_gamma_12']} ({l2['binding_curves']}) | "
            f"area_h_cert_lt_11_42={l2['strictly_below_11_over_42']} | KT_U={oc['union_area']} | KT_CS={oc['cs_lower_bound']}"
        )

    receipt = {
        'schema': 'agpm-moser-ads-r04-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'audited_commit_sha': '605299624ed787b4f91af1094e69189a135df6ab',
        'parent_ads_r03_schema': 'agpm-moser-ads-r03-global-exclusion-forcing-capacity-v1',
        'parent_kt_r01_schema': 'agpm-moser-kt-r01-kakeya-transfer-v1',
        'profiles': profiles,
        'guards': dict(GUARDS),
        'unconditional_self_contained_proof_of_wetzel_sector_proved': False,
        'h_star_continuous_gamma_12_proved': False,
        'h_star_all_W1_universality_at_h_cert_proved': False,
        'exact_moser_convex_constant_alpha_c_solved': False,
        'equality_shape_rigidity_unique_moser_cover_proved': False,
        'nonconvex_moser_global_optimum_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_ADS_R04_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-ads-r04-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'source_sha256_ledger': _source_sha256_ledger(repo),
        'profiles': smoke_rows,
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_ADS_R04_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | ADS-R04 asymmetric Wetzel-sector sections verified below 11/42; continuous h_*, all-W1, alpha_c, rigidity, non-convex, Lean OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
