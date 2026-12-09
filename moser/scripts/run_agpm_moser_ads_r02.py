"""Offline exact ADS-R02 reference producer and independent check runner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.moser_ads_r02_prover import produce
from eml_t2a.agpm.moser_ads_r02_core import canonical, digest, GUARDS
from eml_t2a.agpm.moser_ads_r02_checker import verify


def run(repo_root: str | None = None) -> dict:
    repo = Path(repo_root).resolve() if repo_root else ROOT
    fixtures = json.loads((repo / 'examples/agpm_moser_ads_r02_cases.json').read_text('utf-8'))
    if type(fixtures) is not dict or fixtures.get('schema') != 'agpm-moser-ads-r02-cases-v1':
        raise RuntimeError('malformed ADS-R02 cases fixture')

    profiles = []
    smoke_rows = []
    for spec in fixtures['cases']:
        cert = produce(spec)
        verdict = verify(cert)
        if not verdict.accepted:
            raise RuntimeError(f'ADS-R02 independent verification failed on {spec["case_id"]}: {verdict.detail}')
        profiles.append({
            'id': spec['case_id'],
            'certificate': cert,
            'check': {
                'accepted': True,
                'verdict': verdict.verdict,
                'detail': verdict.detail,
            },
        })
        hlb = cert['unconditional_interior_bound']['h_star_lower_bound']
        crit = cert['critical_section_finite_suite']
        sf = cert['section_family']
        oc = cert['kt_r01_overlap_bridge']['overlap_certificate']
        ms = cert['kt_r01_overlap_bridge']['multiscale_clustering']
        smoke_rows.append({
            'case_id': spec['case_id'],
            'family_preset': spec['family_preset'],
            'curve_count': cert['curve_suite']['count'],
            'area_h0': sf['area_h0'],
            'area_h1_anchor_octagon': sf['area_h1_anchor_octagon'],
            'h_lb_exact': hlb['h_lb_exact'],
            'area_at_h_lb_exact': hlb['area_at_h_lb_exact'],
            'h_cert_gamma': crit['h_cert_gamma'],
            'binding_curves': crit['binding_curves'],
            'area_at_h_cert': crit['area_at_h_cert'],
            'area_ratio_vs_anchor_octagon': crit['area_ratio_vs_anchor_octagon'],
            'kt_bridge_union_area': oc['union_area'],
            'kt_bridge_cs_lower_bound': oc['cs_lower_bound'],
            'kt_bridge_occupied_coarse_boxes': ms['occupied_coarse_boxes'],
        })
        print(
            f"PROFILE: {spec['case_id']} | preset={spec['family_preset']} | "
            f"h_lb={hlb['h_lb_exact']} | h_cert={crit['h_cert_gamma']} ({crit['binding_curves']}) | "
            f"area_h_cert={crit['area_at_h_cert']} (ratio={crit['area_ratio_vs_anchor_octagon']}) | "
            f"KT_U={oc['union_area']} | KT_CS={oc['cs_lower_bound']}"
        )

    receipt = {
        'schema': 'agpm-moser-ads-r02-reference-replay-v1',
        'parent_w20_commit_prefix': '74c5257',
        'parent_kt_r01_schema': 'agpm-moser-kt-r01-kakeya-transfer-v1',
        'profiles': profiles,
        'guards': dict(GUARDS),
        'unconditional_all_W1_universality_at_h_cert_proved': False,
        'approximation_completeness_for_alpha_conv_proved': False,
        'moser_global_optimum_proved': False,
        'lean_coq_checked': False,
    }
    out_path = repo / 'evidence/AGPM_MOSER_ADS_R02_REFERENCE_REPLAY.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(canonical(receipt))

    smoke = {
        'schema': 'agpm-moser-ads-r02-local-smoke-summary-v1',
        'receipt_sha256': digest(receipt),
        'profiles': smoke_rows,
        'guards': dict(GUARDS),
    }
    smoke_path = repo / 'evidence/AGPM_MOSER_ADS_R02_LOCAL_SMOKE_SUMMARY.json'
    smoke_path.write_bytes(canonical(smoke))

    print('RECEIPT_SHA256:', digest(receipt))
    print('RESULT: PASS | ADS-R02 exact rational anchor-depth critical section certificates verified; ADS-3/4/5/6 global claims remain OPEN')
    return receipt


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo-root')
    args = ap.parse_args()
    run(args.repo_root)
