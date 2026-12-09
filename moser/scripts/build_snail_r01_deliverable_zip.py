"""Build the standalone deliverable ZIP requested by EML-AGPM-MOSER-SNAIL-R00.

Outputs <WORKSPACE>/AGPM_Moser/AGPM_Moser_Snail_Gemini_R01_20261123.zip
containing all required deliverables:
- AGPM_Moser_Snail_R01_Final_Report_20261123.md (UTF-8 LF, $...$ / $$...$$)
- config.json
- benchmarks.csv
- placements.json
- counterexamples.json
- proof_obligations.md
- validation.json
- shapes/*.wkt
- figures/*.png
- src/ (SNAIL-R01 core/prover/checker + verification script)
- tests/ (SNAIL-R01 unit & adversarial tests)
- MANIFEST.sha256
"""
from __future__ import annotations

import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'research/AGPM_Moser_Snail_Handoff_R00_20261123/src'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import snail_probe as sp  # type: ignore
from eml_t2a.agpm import moser_ads_r04_core as r4
from eml_t2a.agpm import moser_snail_r01_checker as checker


def _render_shape(geom, path: Path, title: str, color: str = '#2563eb') -> None:
    fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=150)
    polys = list(geom.geoms) if hasattr(geom, 'geoms') else [geom]
    for poly in polys:
        if hasattr(poly, 'exterior'):
            xs, ys = poly.exterior.xy
            ax.fill(xs, ys, alpha=0.55, color=color, edgecolor='#1e293b', linewidth=0.9)
            for hole in poly.interiors:
                hx, hy = hole.xy
                ax.fill(hx, hy, facecolor='white', edgecolor='#64748b', linewidth=0.7)
    ax.set_aspect('equal', adjustable='box')
    ax.set_title(title, fontsize=10)
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def _render_comparison_chart(path: Path) -> None:
    labels = [
        'direct_coil\n(0-fold, B=2.4)',
        'two_fold_coil\n(2-fold, B=2.4)',
        'single_fold_coil\n(1-fold, B=2.4)',
        'single_fold_opt\n(1-fold, opt)',
        'R_univ\n(uncond. rect)',
        'W_rat_11\n(asym. Wetzel)',
    ]
    a_union = [0.65858, 0.49336, 0.42975, 0.35903, 0.58000, 0.26189]
    a_conv = [0.86360, 0.63798, 0.62110, 0.51706, 0.58000, 0.26189]
    x = list(range(len(labels)))
    w = 0.36
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=150)
    ax.bar([i - w / 2 for i in x], a_union, width=w, label='A_union (15/15 fit)', color='#2563eb')
    ax.bar([i + w / 2 for i in x], a_conv, width=w, label='A_conv (convex hull)', color='#94a3b8')
    ax.axhline(219 / 1000, color='#dc2626', linestyle='--', linewidth=1.1, label='Route A lower bound (219/1000 = 0.219)')
    ax.axhline(11 / 42, color='#16a34a', linestyle=':', linewidth=1.2, label='Wetzel benchmark (11/42 = 0.2619)')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel('Area (2D)')
    ax.set_title('SNAIL-R01 Fair Comparison: 0/1/2-Fold Spirals vs Asymmetric W_rat (15 Exact Curves)')
    ax.legend(fontsize=8, loc='upper right')
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def build_zip(out_zip: Path | None = None) -> Path:
    if out_zip is None:
        out_zip = Path(r'<WORKSPACE>\AGPM_Moser\AGPM_Moser_Snail_Gemini_R01_20261123.zip')
    stage = ROOT / 'evidence/_tmp_snail_r01_pack'
    if stage.exists():
        shutil.rmtree(stage)
    pkg = stage / 'AGPM_Moser_Snail_Gemini_R01_20261123'
    (pkg / 'shapes').mkdir(parents=True, exist_ok=True)
    (pkg / 'figures').mkdir(parents=True, exist_ok=True)
    (pkg / 'src').mkdir(parents=True, exist_ok=True)
    (pkg / 'tests').mkdir(parents=True, exist_ok=True)

    receipt = json.loads((ROOT / 'evidence/AGPM_MOSER_SNAIL_R01_REFERENCE_REPLAY.json').read_text('utf-8'))
    smoke = json.loads((ROOT / 'evidence/AGPM_MOSER_SNAIL_R01_LOCAL_SMOKE_SUMMARY.json').read_text('utf-8'))
    cert = receipt['certificate']
    res = checker.verify(cert)
    if not res.accepted:
        raise RuntimeError(f'refusing to package unverified SNAIL-R01 receipt: {res.detail}')

    # 1. Final Markdown Report (UTF-8 LF)
    report_src = (ROOT / 'docs/agpm/AGPM_MOSER_SNAIL_R01_FORMAL_SOURCE_2026-11-23.md').read_text('utf-8')
    (pkg / 'AGPM_Moser_Snail_R01_Final_Report_20261123.md').write_bytes(report_src.replace('\r\n', '\n').encode('utf-8'))

    # 2. config.json
    config = {
        'experiment_id': 'EML-AGPM-MOSER-SNAIL-R01',
        'parent_handoff': 'EML-AGPM-MOSER-SNAIL-R00',
        'fixed_budget_B': 2.4,
        'r00_baseline_rho': 0.06,
        'unsat_outer_grid_denom': 100,
        'unsat_angle_slices_over_t_0_1': 16,
        'test_suite_count': 15,
        'test_suite_ids': [c['curve_id'] for c in cert['curve_suite_15']['curves']],
        'optimized_single_fold_params': {'B': 2.2, 'fold_radius': 0.08, 'fold_leg': 0.25, 'spiral_radius': 0.30, 'pitch': 0.02, 'rho': 0.085},
    }
    (pkg / 'config.json').write_bytes((json.dumps(config, indent=2, sort_keys=True) + '\n').encode('utf-8'))

    # 3. Build shapes (.wkt) & figures (.png)
    w_verts, w_area = r4.polygon_from_supports(r4.NORMALS_W11, r4.S1_W11)
    w_poly = Polygon([(float(x), float(y)) for x, y in w_verts])
    opt_parts = sp.generator_parts(1, budget=2.2, fold_radius=0.08, fold_leg=0.25, spiral_radius=0.30, pitch=0.02, min_radius=0.02)
    opt_sf = unary_union([LineString(p).buffer(0.085, quad_segs=24) for p in opt_parts])

    shapes = {
        'direct_coil_r00': (sp.build_candidate('direct_coil', thickness=0.06, budget=2.4)['shape'], 'direct_coil (B=2.4, rho=0.06) [ALL-SE(2) UNSAT]', '#dc2626'),
        'single_fold_coil_r00': (sp.build_candidate('single_fold_coil', thickness=0.06, budget=2.4)['shape'], 'single_fold_coil (B=2.4, rho=0.06) [ALL-SE(2) UNSAT]', '#ea580c'),
        'two_fold_coil_r00': (sp.build_candidate('two_fold_coil', thickness=0.06, budget=2.4)['shape'], 'two_fold_coil (B=2.4, rho=0.06) [ALL-SE(2) UNSAT]', '#d97706'),
        'single_fold_critical_rho': (sp.build_candidate('single_fold_coil', thickness=0.0956, budget=2.4)['shape'], 'single_fold_coil critical (B=2.4, rho=0.0956, 15/15)', '#2563eb'),
        'single_fold_optimized': (opt_sf, 'single_fold_coil optimized (A_union=0.3590, 15/15)', '#0284c7'),
        'wetzel_W_rat_11': (w_poly, 'wetzel_W_rat_11 (exact area=0.26189 < 11/42, 15/15)', '#16a34a'),
        'rectangle_R_univ': (sp.build_candidate('rectangle_anchor')['shape'], 'rectangle_R_univ (exact area=29/50=0.58, uncond.)', '#64748b'),
        'disk_D_half': (sp.build_candidate('disk_anchor')['shape'], 'disk_D_half (area=pi/4~0.7854, uncond.)', '#64748b'),
    }
    for name, (geom, title, color) in shapes.items():
        (pkg / 'shapes' / f'{name}.wkt').write_bytes((geom.wkt + '\n').encode('utf-8'))
        _render_shape(geom, pkg / 'figures' / f'{name}.png', title, color=color)
    _render_comparison_chart(pkg / 'figures' / 'snail_vs_wetzel_comparison.png')

    # 4. benchmarks.csv
    bench_rows = [
        {'candidate': 'direct_coil_r00', 'folds': 0, 'budget_B': '2.4', 'rho': '0.06', 'A_union': '0.299300', 'A_conv': '0.611855', 'fit_15': '5/15', 'evidence_level': 'RIGOROUS_ALL_SE2_UNSAT_VS_ClosedOct_P1'},
        {'candidate': 'single_fold_coil_r00', 'folds': 1, 'budget_B': '2.4', 'rho': '0.06', 'A_union': '0.281472', 'A_conv': '0.510934', 'fit_15': '9/15', 'evidence_level': 'RIGOROUS_ALL_SE2_UNSAT_VS_ClosedOct_P1'},
        {'candidate': 'two_fold_coil_r00', 'folds': 2, 'budget_B': '2.4', 'rho': '0.06', 'A_union': '0.249877', 'A_conv': '0.418324', 'fit_15': '3/15', 'evidence_level': 'RIGOROUS_ALL_SE2_UNSAT_VS_ClosedOct_P1'},
        {'candidate': 'direct_coil_critical', 'folds': 0, 'budget_B': '2.4', 'rho': '0.1288', 'A_union': '0.658580', 'A_conv': '0.863600', 'fit_15': '15/15', 'evidence_level': 'NUMERICAL_CANDIDATE'},
        {'candidate': 'single_fold_critical', 'folds': 1, 'budget_B': '2.4', 'rho': '0.0956', 'A_union': '0.429750', 'A_conv': '0.621100', 'fit_15': '15/15', 'evidence_level': 'NUMERICAL_CANDIDATE'},
        {'candidate': 'two_fold_critical', 'folds': 2, 'budget_B': '2.4', 'rho': '0.1231', 'A_union': '0.493360', 'A_conv': '0.637980', 'fit_15': '15/15', 'evidence_level': 'NUMERICAL_CANDIDATE'},
        {'candidate': 'single_fold_optimized', 'folds': 1, 'budget_B': '2.2', 'rho': '0.085', 'A_union': '0.359028', 'A_conv': '0.517063', 'fit_15': '15/15', 'evidence_level': 'NUMERICAL_CANDIDATE'},
        {'candidate': 'rectangle_R_univ', 'folds': 'NA', 'budget_B': 'NA', 'rho': 'NA', 'A_union': '0.580000', 'A_conv': '0.580000', 'fit_15': '15/15', 'evidence_level': 'RIGOROUS_UPPER_BOUND_SELF_CONTAINED'},
        {'candidate': 'wetzel_W_rat_11', 'folds': 'NA', 'budget_B': 'NA', 'rho': 'NA', 'A_union': f'{float(w_area):.6f}', 'A_conv': f'{float(w_area):.6f}', 'fit_15': '15/15', 'evidence_level': 'FINITE_SUITE_EXACT_RATIONAL_WITNESS_AND_CONDITIONAL_UPPER_BOUND'},
    ]
    with (pkg / 'benchmarks.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(bench_rows[0].keys()))
        w.writeheader()
        w.writerows(bench_rows)

    # 5. placements.json (exact rational 15/15 placements in W_rat)
    (pkg / 'placements.json').write_bytes((json.dumps(cert['w_rat_15_curve_exact_certificate'], indent=2, sort_keys=True) + '\n').encode('utf-8'))

    # 6. counterexamples.json (exact rational all-SE(2) quadtree UNSAT certs for all 3 R00 snails)
    (pkg / 'counterexamples.json').write_bytes((json.dumps({
        'schema': 'agpm-moser-snail-r01-counterexamples-v1',
        'counterexample_curve': 'ClosedOct_P1',
        'unsat_certificates': cert['r00_snail_all_se2_unsat_certificates'],
    }, indent=2, sort_keys=True) + '\n').encode('utf-8'))

    # 7. proof_obligations.md
    obligations_md = (
        "# Proof Obligations Ledger (`EML-AGPM-MOSER-SNAIL-R01`)\n\n"
        "| Obligation | Status | Evidence Level |\n"
        "| :--- | :--- | :--- |\n"
        "| E0: R00 baseline manifest & 17 unit tests | **CLOSED** | `VERIFIED_BASELINE` |\n"
        "| E1/E2: Fair fixed-budget $B=2.4$ sweep (0/1/2 folds) on 15 exact curves | **CLOSED** | `NUMERICAL_CANDIDATE` |\n"
        "| E3/E4: All-$SE(2)$ `UNSAT` of R00 0/1/2-fold snails at $\\rho=0.06$ vs `ClosedOct_P1` | **CLOSED** | `RIGOROUS_ALL_SE2_UNSAT` (4,515 exact quadtree leaves) |\n"
        "| E4: Exact rational 15/15 simultaneous placement in $W_{\\mathrm{rat}}$ ($<11/42$) | **CLOSED** | `FINITE_SUITE_EXACT_RATIONAL_WITNESS` |\n"
        "| E5.1: Self-contained universality of $W_{\\mathrm{rat}}$ or any snail over all $\\mathcal{W}_1$ | **OPEN** | `OPEN` ($W_{\\mathrm{rat}}$ conditional on Panraksa–Wichiramala 2021) |\n"
        "| E5.2: Matching global lower bound $\\alpha_{\\mathrm{conv}}$ or $\\alpha_{\\mathrm{all}}$ | **OPEN** | `OPEN` (Route A proves $\\alpha_{\\mathrm{conv}} > 219/1000$) |\n"
        "| E5.3: Equality shape rigidity / unique Moser shape | **OPEN** | `OPEN` |\n"
        "| E5.4: Lean / Coq kernel formalization | **OPEN** | `OPEN` |\n"
    )
    (pkg / 'proof_obligations.md').write_bytes(obligations_md.encode('utf-8'))

    # 8. validation.json
    (pkg / 'validation.json').write_bytes((json.dumps(smoke, indent=2, sort_keys=True) + '\n').encode('utf-8'))

    # 9. Copy source & test files
    for src_f in (
        'src/eml_t2a/agpm/moser_snail_r01_core.py',
        'src/eml_t2a/agpm/moser_snail_r01_prover.py',
        'src/eml_t2a/agpm/moser_snail_r01_checker.py',
        'scripts/run_agpm_moser_snail_r01.py',
        'scripts/verify_agpm_moser_snail_r01.py',
    ):
        shutil.copy2(ROOT / src_f, pkg / 'src' / Path(src_f).name)
    for tst_f in (
        'tests/test_moser_agpm_snail_r01_core.py',
        'tests/test_moser_agpm_snail_r01_integration.py',
    ):
        shutil.copy2(ROOT / tst_f, pkg / 'tests' / Path(tst_f).name)

    # 10. Generate MANIFEST.sha256
    manifest_lines = []
    for f in sorted(p for p in pkg.rglob('*') if p.is_file()):
        rel = f.relative_to(pkg).as_posix()
        manifest_lines.append(f'{sha256(f.read_bytes()).hexdigest()}  {rel}')
    (pkg / 'MANIFEST.sha256').write_bytes(('\n'.join(manifest_lines) + '\n').encode('utf-8'))

    # 11. Package ZIP
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(p for p in pkg.rglob('*') if p.is_file()):
            zf.write(f, arcname=f.relative_to(stage).as_posix())

    shutil.rmtree(stage)
    print(f'PACKAGED: {out_zip} ({out_zip.stat().st_size} bytes, {len(manifest_lines) + 1} files)')
    print('ZIP_SHA256:', sha256(out_zip.read_bytes()).hexdigest())
    return out_zip


if __name__ == '__main__':
    build_zip()
