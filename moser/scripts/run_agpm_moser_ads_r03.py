"""Offline exact ADS-R03 reference producer and independent check runner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_ads_r03_prover import produce
from eml_t2a.agpm.moser_ads_r03_core import canonical, digest, GUARDS
from eml_t2a.agpm.moser_ads_r03_checker import verify


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    fixtures = json.loads((repo / 'examples/agpm_moser_ads_r03_cases.json').read_text('utf-8'))
    if type(fixtures) is not dict or fixtures.get('schema') != 'agpm-moser-ads-r03-cases-v1':
        raise RuntimeError('malformed ADS-R03 cases fixture')

    profiles = []
    smoke_rows = []
    for spec in fixtures['cases']:
        cert = produce(spec)
        verdict = verify(cert)
        if not verdict.accepted:
            raise RuntimeError(f'ADS-R03 independent verification failed on {spec["case_id"]}: {verdict.detail}')
        profiles.append({
            'id': spec['case_id'],
            'certificate': cert,
            'check': {
                'accepted': True,
                'verdict': verdict.verdict,
                'detail': verdict.detail,
            },
        })
        ra = cert['route_a_global_exclusion']
        sw = cert['alpha_c_unconditional_sandwich']
        udb = cert['unconditional_interior_depth_bound']
        crit = cert['critical_section_12_curve_suite']
        oc = cert['kt_r01_overlap_bridge']['overlap_certificate']
        ms = cert['kt_r01_overlap_bridge']['multiscale_clustering']
        smoke_rows.append({
            'case_id': spec['case_id'],
            'family_preset': spec['family_preset'],
            'curve_count': cert['curve_suite']['count'],
            'alpha_c_lb_strict': sw['lower_bound_strict'],
            'alpha_c_ub_R_univ': sw['upper_bound_universal_R_univ'],
            'route_a_sharpest_family': ra['sharpest_forcing_family'],
            'h_lb_strict': udb['h_lb_strict'],
            'h_cert_gamma': crit['h_cert_gamma'],
            'depth_gap': crit['depth_gap_above_unconditional_lb'],
            'binding_curves': crit['binding_curves'],
            'area_at_h_cert': crit['area_at_h_cert'],
            'area_ratio_vs_R_univ': crit['area_ratio_vs_R_univ'],
            'kt_bridge_union_area': oc['union_area'],
            'kt_bridge_cs_lower_bound': oc['cs_lower_bound'],
            'kt_bridge_occupied_coarse_boxes': ms['occupied_coarse_boxes'],
        })
        print(
            f"PROFILE: {spec['case_id']} | sandwich={sw['lower_bound_strict']}<alpha_c<={sw['upper_bound_universal_R_univ']} | "
            f"h_lb={udb['h_lb_strict']} < h_cert={crit['h_cert_gamma']} ({crit['binding_curves']}) | "
            f"area_h_cert={crit['area_at_h_cert']} | KT_U={oc['union_area']} | KT_CS={oc['cs_lower_bound']}"
        )

    receipt = {
        'schema': 'agpm-moser-ads-r03-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_ads_r02_schema': 'agpm-moser-ads-r02-anchor-depth-critical-sections-v1',
        'parent_kt_r01_schema': 'agpm-moser-kt-r01-kakeya-transfer-v1',
        'profiles': profiles,
        'guards': dict(GUARDS),
        'exact_moser_convex_constant_alpha_c_solved': False,
        'unconditional_all_W1_universality_at_h_cert_proved': False,
        'matching_global_lower_bound_beta_eq_a_star_proved': False,
        'equality_shape_rigidity_unique_moser_cover_proved': False,
        'nonconvex_moser_global_optimum_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_ADS_R03_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-ads-r03-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'profiles': smoke_rows,
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_ADS_R03_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | ADS-R03 exact rational global-exclusion & forcing-capacity certificates verified; exact alpha_c / shape rigidity / non-convex / Lean remain OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
