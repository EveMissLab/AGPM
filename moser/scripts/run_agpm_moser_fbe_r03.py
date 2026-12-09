"""Offline exact FBE-R03 reference producer and independent check runner.

Pure stdlib, zero-float exact rational producer/verifier for EML-AGPM-MOSER-FBE-R03.
Explicitly tracks BOTH receipt_sha256 (canonical JSON replay digest) AND
source_sha256_ledger (raw-byte SHA-256 of all 9 Moser R-series formal Markdown
sources) in LOCAL_SMOKE_SUMMARY.json.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_fbe_r03_prover import produce
from eml_t2a.agpm.moser_fbe_r03_core import (
    canonical,
    digest,
    GUARDS,
    PARENT_FBE_R02_SCHEMA,
    PARENT_KT_R01_SCHEMA,
    CROSS_AUDIT_R02_SOURCE_ID,
)
from eml_t2a.agpm.moser_fbe_r03_checker import verify

FORMAL_SOURCE_PATHS = (
    'docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R04_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_SNAIL_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R00_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R03_FORMAL_SOURCE_2026-11-24.md',
)


def _source_sha256_ledger(repo: Path) -> dict[str, str | None]:
    ledger: dict[str, str | None] = {}
    for rel in FORMAL_SOURCE_PATHS:
        p = repo / rel
        ledger[rel] = sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    return ledger


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT

    cert = produce(delta_str='1/16', rho_str='1/8', samples_per_segment=4)
    verdict = verify(cert)
    if not verdict.accepted:
        raise RuntimeError(f'FBE-R03 independent verification failed: {verdict.detail}')

    uc = cert['all_o2_farkas_unsat_certificate_vs_fbe_r02']
    print(
        f"ALL-O(2) FARKAS UNSAT: {uc['excluded_curve_id']} vs {uc['target_hull_id']} | "
        f"leaves={uc['leaf_count']} | max_depth={uc['max_dyadic_depth']} | "
        f"eps>{uc['required_eps_lower_bound']}={uc['strictly_robust_above_threshold']}"
    )

    efh = cert['exact_free_boundary_hull_r03']
    aw = efh['spontaneous_central_asymmetry_witness']
    kkt_list = cert['exact_kkt_static_equilibrium_certificates']
    oc = cert['kt_r01_overlap_bridge']['overlap_certificate']
    ms = cert['kt_r01_overlap_bridge']['multiscale_clustering']

    print(
        f"EXACT HULL K_fbe3: {efh['vertex_count']} vertices | "
        f"area_exact={efh['area_exact']} | strictly_below_223_over_852={efh['strictly_below_archimedes_pi_over_12']} | "
        f"asymmetric={aw['strictly_centrally_asymmetric']} (witness v{aw['witness_hull_vertex_idx']} vs e{aw['violated_hull_edge_idx']})"
    )
    for kc in kkt_list:
        print(
            f"EXACT KKT PILLAR: {kc['curve_id']} | contacts={kc['contact_vertex_count']} verts / "
            f"{kc['active_pair_count']} pairs | net_force={kc['exact_net_force']} | net_torque={kc['exact_net_torque']}"
        )
    print(
        f"KT-R01 BRIDGE: coarse_boxes={ms['occupied_coarse_boxes']} | "
        f"max_mult={ms['max_coarse_multiplicity']} | coarse_upper_cover={ms['coarse_area_upper_cover']}"
    )

    receipt = {
        'schema': 'agpm-moser-fbe-r03-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_fbe_r02_commit_prefix': 'f6057e7',
        'parent_fbe_r02_schema': PARENT_FBE_R02_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'cross_audit_r02_source_id': CROSS_AUDIT_R02_SOURCE_ID,
        'certificate': cert,
        'check': {
            'accepted': True,
            'verdict': verdict.verdict,
            'detail': verdict.detail,
        },
        'guards': dict(GUARDS),
        'all_W1_universality_of_K_fbe3_proved': False,
        'exact_moser_convex_constant_alpha_c_solved': False,
        'equality_shape_rigidity_unique_moser_cover_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_FBE_R03_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-fbe-r03-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'source_sha256_ledger': _source_sha256_ledger(repo),
        'summary': {
            'curve_count': cert['curve_suite_19']['count'],
            'pairwise_noncongruent_pairs': cert['curve_suite_19']['pairwise_noncongruent_pairs'],
            'enantiomer_pairs_included': cert['curve_suite_19']['enantiomer_pairs_included'],
            'all_o2_farkas_unsat_vs_fbe_r02': {
                'excluded_curve_id': uc['excluded_curve_id'],
                'target_hull_id': uc['target_hull_id'],
                'leaf_count': uc['leaf_count'],
                'max_dyadic_depth': uc['max_dyadic_depth'],
                'global_l1_robust_eps_exact': uc['global_l1_robust_eps_exact'],
                'strictly_robust_above_1_over_3000': uc['strictly_robust_above_threshold'],
            },
            'hull_vertex_count': efh['vertex_count'],
            'hull_area_exact': efh['area_exact'],
            'parent_fbe_r02_area_exact': efh['parent_fbe_r02_area_exact'],
            'archimedes_pi_over_12_lower_bound': efh['archimedes_pi_over_12_lower_bound'],
            'strictly_below_archimedes_pi_over_12': efh['strictly_below_archimedes_pi_over_12'],
            'strictly_below_11_over_42': efh['strictly_below_11_over_42'],
            'strictly_centrally_asymmetric': aw['strictly_centrally_asymmetric'],
            'exact_kkt_pillar_curves': [kc['curve_id'] for kc in kkt_list],
            'kt_bridge_union_area': oc['union_area'],
            'kt_bridge_cs_lower_bound': oc['cs_lower_bound'],
            'kt_bridge_occupied_coarse_boxes': ms['occupied_coarse_boxes'],
            'kt_bridge_max_coarse_multiplicity': ms['max_coarse_multiplicity'],
        },
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_FBE_R03_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print(
        'RESULT: PASS | FBE-R03 pure-stdlib exact rational All-O(2) Farkas UNSAT (35 leaves), '
        '19-curve enantiomer-complete hull K_fbe3 (< 223/(71*12) < pi/12), 3 exact KKT pillars, '
        'and KT-R01 bridge verified; all-W1 universality, exact alpha_c, shape rigidity, Lean OPEN'
    )
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
