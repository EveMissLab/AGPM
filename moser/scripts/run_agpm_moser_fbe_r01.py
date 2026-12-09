"""Offline exact FBE-R01 reference producer and independent check runner.

Pure stdlib, zero-float exact rational producer/verifier for EML-AGPM-MOSER-FBE-R01.
Explicitly tracks BOTH receipt_sha256 (canonical JSON replay digest) AND
source_sha256_ledger (raw-byte SHA-256 of all 7 Moser R-series formal Markdown
sources) in LOCAL_SMOKE_SUMMARY.json.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_fbe_r01_prover import produce
from eml_t2a.agpm.moser_fbe_r01_core import canonical, digest, GUARDS, PARENT_FBE_R00_SCHEMA, PARENT_KT_R01_SCHEMA
from eml_t2a.agpm.moser_fbe_r01_checker import verify

FORMAL_SOURCE_PATHS = (
    'docs/agpm/AGPM_MOSER_KT_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R02_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R03_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_ADS_R04_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_SNAIL_R01_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R00_FORMAL_SOURCE_2026-11-23.md',
    'docs/agpm/AGPM_MOSER_FBE_R01_FORMAL_SOURCE_2026-11-23.md',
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
        raise RuntimeError(f'FBE-R01 independent verification failed: {verdict.detail}')

    efh = cert['exact_free_boundary_hull']
    aw = efh['spontaneous_central_asymmetry_witness']
    kkt_list = cert['exact_kkt_static_equilibrium_certificates']
    oc = cert['kt_r01_overlap_bridge']['overlap_certificate']
    ms = cert['kt_r01_overlap_bridge']['multiscale_clustering']

    print(
        f"EXACT HULL K_fbe: {efh['vertex_count']} vertices | "
        f"area_exact={efh['area_exact']} | strictly_below_11_over_42={efh['strictly_below_11_over_42']} | "
        f"asymmetric={aw['strictly_centrally_asymmetric']} (witness v{aw['witness_hull_vertex_idx']} vs e{aw['violated_hull_edge_idx']})"
    )
    for kc in kkt_list:
        print(
            f"EXACT KKT PILLAR: {kc['curve_id']} | contacts={kc['contact_vertex_count']} verts / "
            f"{kc['active_pair_count']} pairs | net_force={kc['exact_net_force']} | net_torque={kc['exact_net_torque']}"
        )
    print(
        f"KT-R01 BRIDGE: U={oc['union_area']} | S={oc['sum_areas']} | "
        f"CS_LB={oc['cs_lower_bound']} | coarse_boxes={ms['occupied_coarse_boxes']} | "
        f"max_mult={ms['max_coarse_multiplicity']}"
    )

    receipt = {
        'schema': 'agpm-moser-fbe-r01-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_fbe_r00_commit_prefix': '52e6856',
        'parent_fbe_r00_schema': PARENT_FBE_R00_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'certificate': cert,
        'check': {
            'accepted': True,
            'verdict': verdict.verdict,
            'detail': verdict.detail,
        },
        'guards': dict(GUARDS),
        'all_W1_universality_of_K_fbe_proved': False,
        'exact_moser_convex_constant_alpha_c_solved': False,
        'equality_shape_rigidity_unique_moser_cover_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_FBE_R01_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-fbe-r01-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'source_sha256_ledger': _source_sha256_ledger(repo),
        'summary': {
            'curve_count': cert['curve_suite_15']['count'],
            'hull_vertex_count': efh['vertex_count'],
            'hull_area_exact': efh['area_exact'],
            'margin_below_11_over_42': efh['margin_below_11_over_42'],
            'strictly_below_11_over_42': efh['strictly_below_11_over_42'],
            'strictly_above_route_a_219_over_1000': efh['strictly_above_route_a_219_over_1000'],
            'strictly_centrally_asymmetric': aw['strictly_centrally_asymmetric'],
            'asymmetry_witness_vertex_idx': aw['witness_hull_vertex_idx'],
            'asymmetry_violated_edge_idx': aw['violated_hull_edge_idx'],
            'exact_kkt_pillar_curves': [kc['curve_id'] for kc in kkt_list],
            'kt_bridge_union_area': oc['union_area'],
            'kt_bridge_sum_areas': oc['sum_areas'],
            'kt_bridge_cs_lower_bound': oc['cs_lower_bound'],
            'kt_bridge_occupied_coarse_boxes': ms['occupied_coarse_boxes'],
            'kt_bridge_max_coarse_multiplicity': ms['max_coarse_multiplicity'],
        },
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_FBE_R01_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print(
        'RESULT: PASS | FBE-R01 pure-stdlib exact rational free-boundary hull, '
        'spontaneous asymmetry, Fraction(0,1) KKT pillars, and KT-R01 bridge verified; '
        'all-W1 universality, exact alpha_c, shape rigidity, Lean OPEN'
    )
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
