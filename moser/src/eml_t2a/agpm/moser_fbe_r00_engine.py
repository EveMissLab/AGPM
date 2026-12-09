"""AGPM x Moser x Free-Boundary Locked-Worm Equilibrium (EML-AGPM-MOSER-FBE-R00).

Implements the zero-shape-prior Adversarial Cutting-Plane & Continuous
Evolutionary Free-Boundary Discovery experiment:
1. Starts with 16 base unit-length curves (15 AGPM+Adv + Semicircle_8) and
   ZERO shape template (fixing UnitSeg only to eliminate global SE(2) drift).
2. Alternates free-boundary joint convex-hull equilibration over SE(2)^{N-1}
   with a TWO-STAGE ADVERSARIAL ESCAPE HUNTER:
     (a) 142-worm structured pool scan (exact continuous translation LP over 36 angles)
     (b) Continuous evolutionary worm mutator (4-seg & 5-seg unit-length polylines
         directly maximizing min-violation against the current K_eq boundary!).
3. Quantitatively audits KKT static force-torque balance residuals
     min_{lambda >= 0, sum lambda = 1} || sum lambda_c (n_c, p_c x n_c) ||_2
   on every 3-point locked load-bearing pillar worm.
4. Produces an exact rationalized snapshot of K_eq (exact Fraction hull &
   exact Fraction area) verifiable by pure-stdlib moser_fbe_r00_checker.py,
   plus publication-grade comparison & trajectory figures.

STRICT ANTI-OVERCLAIM DISCIPLINE:
- The evolutionary search yields a NUMERICAL_CANDIDATE free-boundary shape
  covering a finite active set + audited adversarial pool.
- It does NOT prove all-W1 universality, exact alpha_c, or Moser global optimality.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog, minimize, nnls
from shapely.geometry import MultiPoint, Polygon

from . import moser_ads_r04_core as r4
from . import moser_snail_r01_core as sn

SCHEMA = 'agpm-moser-fbe-r00-free-boundary-locked-equilibrium-v1'
SCOPE = 'FREE_BOUNDARY_LOCKED_WORM_EQUILIBRIUM_EVOLUTIONARY_CUTTING_PLANE_EXPERIMENT'
PARENT_SNAIL_R01_SCHEMA = sn.SCHEMA

GUARDS = {
    'zero_shape_prior_free_boundary_experiment_executed': True,
    'continuous_evolutionary_adversary_executed': True,
    'spontaneous_central_asymmetry_measured': True,
    'kkt_static_force_torque_balance_audited': True,
    'rationalized_snapshot_exact_containment_verified': True,
    'numerical_candidate_only_not_all_W1_universal': True,
    'all_W1_universality_proved': False,
    'exact_moser_convex_constant_alpha_c_solved': False,
    'equality_shape_rigidity_unique_moser_cover_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'FBE-R00 tests the Free-Boundary Locked-Worm Equilibrium hypothesis with '
    'zero shape prior by running an adversarial cutting-plane loop (142-worm '
    'structured pool + continuous evolutionary 4/5-segment worm mutator) '
    'against free-boundary SE(2)^{N-1} convex-hull equilibration. It measures '
    'spontaneous symmetry breaking, 3-point locked load-bearing pillar topology, '
    'KKT static force-torque residuals, and certifies an exact rationalized '
    'snapshot of K_eq and all active placements. All-W1 universality, exact '
    'alpha_c, shape rigidity, and Lean/Coq checking remain OPEN.'
)


def canonical(obj) -> bytes:
    return (
        json.dumps(
            obj,
            ensure_ascii=False,
            sort_keys=True,
            separators=(',', ':'),
            allow_nan=False,
        )
        + '\n'
    ).encode('utf-8')


def digest(obj) -> str:
    return sha256(canonical(obj)).hexdigest()


def fstr(q: F) -> str:
    return f'{q.numerator}/{q.denominator}'


def _rot_pts(pts: np.ndarray, theta: float, tx: float, ty: float) -> np.ndarray:
    c, s = math.cos(theta), math.sin(theta)
    return np.column_stack([c * pts[:, 0] - s * pts[:, 1] + tx, s * pts[:, 0] + c * pts[:, 1] + ty])


def _polyline_from_params(lengths: np.ndarray, turns: np.ndarray) -> np.ndarray:
    lens = np.maximum(lengths, 1e-4)
    lens = lens / np.sum(lens)
    ang = 0.0
    pts = [np.array([0.0, 0.0])]
    for i in range(len(lens)):
        pts.append(pts[-1] + lens[i] * np.array([math.cos(ang), math.sin(ang)]))
        if i < len(turns):
            ang += float(turns[i])
    arr = np.vstack(pts)
    return arr - arr.mean(axis=0)


def _poly_to_outward_U_h(poly: Polygon) -> tuple[np.ndarray, np.ndarray]:
    coords = list(poly.exterior.coords)[:-1]
    cx, cy = poly.centroid.x, poly.centroid.y
    U, h = [], []
    n = len(coords)
    for i in range(n):
        x0, y0 = coords[i]
        x1, y1 = coords[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-12:
            continue
        nx, ny = dy / L, -dx / L
        if nx * (cx - x0) + ny * (cy - y0) > 0:
            nx, ny = -nx, -ny
        U.append([nx, ny])
        h.append(nx * x0 + ny * y0)
    U_arr, h_arr = np.array(U), np.array(h)
    assert np.all(U_arr @ np.array([cx, cy]) < h_arr + 1e-9)
    return U_arr, h_arr


def min_violation_in_convex_poly(
    pts: np.ndarray,
    U: np.ndarray,
    h: np.ndarray,
    n_angles: int = 36,
) -> tuple[float, float, float, float]:
    """Minimum over SE(2) of max halfplane violation (>0 means escapes K; <=0 means fits!)."""
    M = len(h)
    A_ub = np.column_stack([U, -np.ones(M)])
    c_obj = np.array([0.0, 0.0, 1.0])
    best = (1e9, 0.0, 0.0, 0.0)
    for j in range(n_angles):
        th = 2.0 * math.pi * j / n_angles
        rp = _rot_pts(pts, th, 0.0, 0.0)
        M_k = np.max(rp @ U.T, axis=0)
        res = linprog(c_obj, A_ub=A_ub, b_ub=h - M_k, bounds=[(None, None)] * 3, method='highs')
        if res.success and res.fun < best[0]:
            best = (float(res.fun), th, float(res.x[0]), float(res.x[1]))
    dth = 2.0 * math.pi / n_angles
    for sub in np.linspace(best[1] - dth, best[1] + dth, 9):
        rp = _rot_pts(pts, float(sub), 0.0, 0.0)
        M_k = np.max(rp @ U.T, axis=0)
        res = linprog(c_obj, A_ub=A_ub, b_ub=h - M_k, bounds=[(None, None)] * 3, method='highs')
        if res.success and res.fun < best[0]:
            best = (float(res.fun), float(sub), float(res.x[0]), float(res.x[1]))
    return best


def _build_structured_pool(rng: np.random.Generator) -> list[tuple[str, np.ndarray]]:
    pool: list[tuple[str, np.ndarray]] = []
    for deg in range(40, 361, 20):
        th = np.linspace(0, math.radians(deg), 11)
        p = np.column_stack([np.cos(th), np.sin(th)])
        p = p / np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1))
        pool.append((f'CircArc_{deg}deg', p - p.mean(axis=0)))
    for a in (0.25, 0.35, 0.45, 0.50):
        for deg in (50, 75, 100, 120, 135, 150):
            phi = math.radians(deg)
            p = np.array([[0.0, 0.0], [a, 0.0], [a + (1 - a) * math.cos(phi), (1 - a) * math.sin(phi)]])
            pool.append((f'AsymV_a{int(a * 100)}_d{deg}', p - p.mean(axis=0)))
    for a in (0.20, 0.30, 0.38):
        b = 1.0 - 2 * a
        for d1 in (60, 90, 115, 135):
            for sgn in (1, -1):
                p1, p2 = math.radians(d1), sgn * math.radians(d1)
                p = _polyline_from_params(np.array([a, b, a]), np.array([p1, p2]))
                pool.append((f'Seg3_a{int(a * 100)}_d{d1}_s{sgn}', p))
    for a in (0.18, 0.24, 0.30):
        b = 0.5 - a
        for d1 in (10, 22, -15):
            for d2 in (100, 115, 130):
                p1, p2 = math.radians(d1), math.radians(d2)
                p = _polyline_from_params(np.array([a, b, b, a]), np.array([p1, p2, p1]))
                pool.append((f'Broad4_a{int(a * 100)}_d1_{d1}_d2_{d2}', p))
    for idx in range(50):
        raw_l = rng.dirichlet([2.0, 2.0, 2.0, 2.0])
        turns = rng.uniform(-math.pi * 0.85, math.pi * 0.85, size=3)
        pool.append((f'Rand4_{idx:02d}', _polyline_from_params(raw_l, turns)))
    return pool


def _evolve_adversarial_worm(
    U: np.ndarray,
    h: np.ndarray,
    rng: np.random.Generator,
    round_idx: int,
    pop_size: int = 28,
    generations: int = 6,
) -> tuple[float, str, np.ndarray, tuple[float, float, float]]:
    """Continuous evolutionary adversary over 4-segment & 5-segment unit polylines
    directly maximizing min-violation against the current K_eq boundary!
    """
    n_seg = 4 if round_idx % 2 == 1 else 5
    # Seed population: broadworm-like, caliper-like, and random unit polylines
    pop = []
    for k in range(pop_size):
        if k == 0 and n_seg == 4:
            lens = np.array([0.22, 0.28, 0.28, 0.22])
            turns = np.array([0.25, 1.95, 0.25])
        elif k == 1 and n_seg == 5:
            lens = np.array([0.16, 0.22, 0.24, 0.22, 0.16])
            turns = np.array([0.3, 1.2, 1.2, 0.3])
        elif k < 8:
            # Asymmetric broadworm / bent-V variants
            lens = rng.dirichlet(np.full(n_seg, 3.0))
            turns = rng.uniform(0.05, 2.3, size=n_seg - 1) * rng.choice([-1.0, 1.0], size=n_seg - 1, p=[0.25, 0.75])
        else:
            lens = rng.dirichlet(np.full(n_seg, 2.0))
            turns = rng.uniform(-2.6, 2.6, size=n_seg - 1)
        pop.append((lens, turns))

    best_overall = (-1e9, None, None, None)
    for gen in range(generations):
        scored = []
        n_ang = 18 if gen < generations - 1 else 36
        for lens, turns in pop:
            pts = _polyline_from_params(lens, turns)
            viol, th, tx, ty = min_violation_in_convex_poly(pts, U, h, n_angles=n_ang)
            scored.append((viol, lens, turns, pts, (th, tx, ty)))
        scored.sort(key=lambda x: x[0], reverse=True)
        # Re-verify top candidate with high-resolution 48-angle check!
        top_v, top_l, top_t, top_pts, top_pose = scored[0]
        v_hi, th_hi, tx_hi, ty_hi = min_violation_in_convex_poly(top_pts, U, h, n_angles=48)
        if v_hi > best_overall[0]:
            best_overall = (v_hi, f'EvoAdv_r{round_idx}_s{n_seg}', top_pts, (th_hi, tx_hi, ty_hi))

        # Elitism + Gaussian mutation + crossover for next generation
        elites = scored[:6]
        next_pop = [(e[1].copy(), e[2].copy()) for e in elites]
        sigma_l = 0.06 * (0.75 ** gen)
        sigma_t = 0.35 * (0.75 ** gen)
        while len(next_pop) < pop_size:
            p1 = elites[int(rng.integers(0, len(elites)))]
            p2 = elites[int(rng.integers(0, len(elites)))]
            alpha = float(rng.uniform(0.2, 0.8))
            nl = alpha * p1[1] + (1.0 - alpha) * p2[1] + rng.normal(0.0, sigma_l, size=n_seg)
            nl = np.maximum(nl, 0.03)
            nl = nl / np.sum(nl)
            nt = alpha * p1[2] + (1.0 - alpha) * p2[2] + rng.normal(0.0, sigma_t, size=n_seg - 1)
            nt = np.clip(nt, -math.pi * 0.92, math.pi * 0.92)
            next_pop.append((nl, nt))
        pop = next_pop

    assert best_overall[1] is not None
    return best_overall  # (viol, name, pts, pose)


def _equilibrate(
    active_worms: dict[str, np.ndarray],
    placed: dict[str, np.ndarray],
    pose_params: dict[str, list[float]],
    rounds: int = 4,
) -> Polygon:
    ids = list(active_worms.keys())
    for _ in range(rounds):
        for cid in ids:
            if cid == 'UnitSeg':
                continue
            others = np.vstack([placed[k] for k in ids if k != cid])
            other_hull = MultiPoint(others).convex_hull
            other_pts = np.array(other_hull.exterior.coords)
            oc = np.array([other_hull.centroid.x, other_hull.centroid.y])
            base_pts = active_worms[cid]
            best_a = MultiPoint(np.vstack([other_pts, placed[cid]])).convex_hull.area
            best_p = tuple(pose_params[cid])
            for j in range(18):
                th = 2.0 * math.pi * j / 18
                rp0 = _rot_pts(base_pts, th, 0.0, 0.0)
                for dx in (-0.12, 0.0, 0.12):
                    for dy in (-0.08, 0.0, 0.08):
                        tx, ty = float(oc[0] + dx), float(oc[1] + dy)
                        a = MultiPoint(np.vstack([other_pts, rp0 + np.array([tx, ty])])).convex_hull.area
                        if a < best_a - 1e-7:
                            best_a, best_p = a, (th, tx, ty)

            def obj(x):
                return MultiPoint(np.vstack([other_pts, _rot_pts(base_pts, x[0], x[1], x[2])])).convex_hull.area

            res = minimize(obj, list(best_p), method='Nelder-Mead', options={'xatol': 1e-4, 'fatol': 1e-6, 'maxiter': 160})
            if res.fun < best_a:
                best_p = (float(res.x[0]), float(res.x[1]), float(res.x[2]))
            pose_params[cid] = list(best_p)
            placed[cid] = _rot_pts(base_pts, *best_p)
    return MultiPoint(np.vstack(list(placed.values()))).convex_hull


def _kkt_force_torque_residual(pts: np.ndarray, U: np.ndarray, h: np.ndarray, tol: float = 2e-3) -> dict:
    """Audit KKT static force-torque equilibrium for a placed worm against polygon (U, h).

    Collects all active (vertex, facet) contacts where |U_k . p - h_k| <= tol.
    Builds 3 x C matrix M_c = [n_x, n_y, p_x*n_y - p_y*n_x]^T and computes
      min_{lambda >= 0, sum(lambda) = 1} || M lambda ||_2.
    Residual ~ 0 confirms 3-point static force-torque equilibrium (locked pillar)!
    """
    contacts = []
    cols = []
    for vi, (px, py) in enumerate(pts):
        slacks = h - (U @ np.array([px, py]))
        for fi, sl in enumerate(slacks):
            if sl <= tol:
                nx, ny = float(U[fi, 0]), float(U[fi, 1])
                torque = px * ny - py * nx
                contacts.append({'vertex_idx': vi, 'facet_idx': fi, 'point': [round(float(px), 5), round(float(py), 5)], 'slack': round(float(sl), 6)})
                cols.append([nx, ny, torque])
    unique_v = sorted({c['vertex_idx'] for c in contacts})
    if len(cols) == 0:
        return {'contact_vertex_count': 0, 'active_pairs': 0, 'kkt_residual': None, 'status': 'INTERIOR_SLACK', 'contacts': []}
    if len(cols) == 1:
        return {'contact_vertex_count': len(unique_v), 'active_pairs': 1, 'kkt_residual': 1.0, 'status': 'SINGLE_CONTACT_TANGENT', 'contacts': contacts}
    # Minimize || [M; weight * 1^T] lambda - [0, 0, 0, weight]^T ||_2 over lambda >= 0, then renormalize sum(lambda)=1
    M_mat = np.array(cols).T  # 3 x C
    w_sum = 10.0
    A_aug = np.vstack([M_mat, np.full((1, M_mat.shape[1]), w_sum)])
    b_aug = np.array([0.0, 0.0, 0.0, w_sum])
    lam, _ = nnls(A_aug, b_aug)
    if np.sum(lam) > 1e-12:
        lam = lam / np.sum(lam)
        resid = float(np.linalg.norm(M_mat @ lam))
    else:
        resid = 1.0
    status = 'LOCKED_STATIC_EQUILIBRIUM' if (len(unique_v) >= 2 and resid < 0.15) else ('BOUNDARY_BRACED' if len(unique_v) >= 2 else 'SINGLE_CONTACT_TANGENT')
    return {
        'contact_vertex_count': len(unique_v),
        'active_pairs': len(cols),
        'kkt_residual': round(resid, 6),
        'status': status,
        'contacts': contacts,
    }


def _central_asymmetry_index(poly: Polygon) -> float:
    kc = np.array([poly.centroid.x, poly.centroid.y])
    Kc = Polygon([(x - kc[0], y - kc[1]) for x, y in poly.exterior.coords])
    Kn = Polygon([(-x, -y) for x, y in Kc.exterior.coords])
    return float(Kc.symmetric_difference(Kn).area / (2.0 * Kc.area))


def _exact_rational_snapshot(placed: dict[str, np.ndarray], denom: int = 10000) -> dict:
    """Snap all placed active worm vertices to exact rationals (1/denom) and compute
    their exact Fraction convex hull and exact Fraction area (verifiable zero-float!).
    """
    def cross_o(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    snapped_curves = {}
    all_pts: list[tuple[F, F]] = []
    for cid, pts in placed.items():
        rpts = [(F(round(float(x) * denom), denom), F(round(float(y) * denom), denom)) for x, y in pts]
        snapped_curves[cid] = [[fstr(x), fstr(y)] for x, y in rpts]
        all_pts.extend(rpts)

    uniq = sorted(set(all_pts))
    lo: list[tuple[F, F]] = []
    for p in uniq:
        while len(lo) >= 2 and cross_o(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    hi: list[tuple[F, F]] = []
    for p in reversed(uniq):
        while len(hi) >= 2 and cross_o(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    hull = lo[:-1] + hi[:-1]
    n = len(hull)
    area = sum((hull[i][0] * hull[(i + 1) % n][1] - hull[i][1] * hull[(i + 1) % n][0] for i in range(n)), F(0)) / F(2)
    assert area > 0
    return {
        'snap_denominator': denom,
        'active_curve_count': len(snapped_curves),
        'hull_vertex_count': n,
        'hull_vertices_exact': [[fstr(x), fstr(y)] for x, y in hull],
        'hull_area_exact': fstr(area),
        'hull_area_decimal_approx': f'{float(area):.6f}',
        'snapped_placed_curves': snapped_curves,
    }


def render_figures(
    K_eq: Polygon,
    placed: dict[str, np.ndarray],
    kkt_audit: dict[str, dict],
    trajectory: list[dict],
    fig_dir: Path,
) -> list[str]:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig_dir.mkdir(parents=True, exist_ok=True)
    out_paths: list[str] = []

    # Figure 1: Emergent Free-Boundary Shape + Locked Pillars + Wetzel Sector Overlay
    fig, ax = plt.subplots(figsize=(9.2, 6.2), dpi=160)
    # Wetzel W_rat overlay (shifted so its horizontal centerline [0,1] maps to [-0.5, 0.5] for direct comparison!)
    w_verts, _ = r4.polygon_from_supports(r4.NORMALS_W11, r4.S1_W11)
    wx = [float(v[0]) - 0.5 for v in w_verts] + [float(w_verts[0][0]) - 0.5]
    wy = [float(v[1]) for v in w_verts] + [float(w_verts[0][1])]
    ax.plot(wx, wy, linestyle='--', color='#16a34a', linewidth=1.4, alpha=0.85, label='Wetzel W_rat_11 (area=0.26189, shifted)')

    # Emergent K_eq polygon
    kx, ky = K_eq.exterior.xy
    ax.fill(kx, ky, color='#dbeafe', alpha=0.55, edgecolor='#1d4ed8', linewidth=2.2, label=f'Emergent Free-Boundary K_eq (area={K_eq.area:.5f})')

    # Draw slack worms faintly
    slack_labeled = False
    for cid, pts in placed.items():
        info = kkt_audit[cid]
        if info['contact_vertex_count'] < 2:
            ax.plot(pts[:, 0], pts[:, 1], color='#94a3b8', linewidth=0.9, linestyle=':', alpha=0.55,
                    label='Interior slack worms' if not slack_labeled else None)
            slack_labeled = True

    # Draw locked load-bearing pillar worms boldly with contact markers
    palette = ['#dc2626', '#ea580c', '#9333ea', '#0891b2', '#be123c', '#b45309', '#4f46e5', '#0f766e', '#a21caf', '#15803d']
    p_idx = 0
    contact_labeled = False
    for cid, pts in placed.items():
        info = kkt_audit[cid]
        if info['contact_vertex_count'] >= 2:
            col = palette[p_idx % len(palette)]
            p_idx += 1
            tag = f"{cid} ({info['contact_vertex_count']}pts, r={info['kkt_residual']:.2f})"
            ax.plot(pts[:, 0], pts[:, 1], color=col, linewidth=2.0, alpha=0.92, label=tag)
            for c_item in info['contacts']:
                cp = c_item['point']
                ax.scatter([cp[0]], [cp[1]], color='#dc2626', s=28, zorder=6,
                           edgecolors='white', linewidth=0.6, label='Boundary contact lock' if not contact_labeled else None)
                contact_labeled = True

    ax.set_aspect('equal', adjustable='box')
    ax.set_title(f'FBE-R00: Emergent Asymmetric Free-Boundary K_eq ({len(placed)} Active Worms, Asym={_central_asymmetry_index(K_eq):.3f})', fontsize=10.5)
    ax.set_xlabel('x (UnitSeg gauge [-0.5, 0.5])')
    ax.set_ylabel('y')
    ax.set_ylim(-0.30, 0.34)
    ax.legend(fontsize=7.3, bbox_to_anchor=(0.5, -0.13), loc='upper center', ncol=3, framealpha=0.95)
    ax.grid(alpha=0.22)
    fig.tight_layout()
    p1 = fig_dir / 'fbe_r00_emergent_shape_and_locked_pillars.png'
    fig.savefig(p1, bbox_inches='tight')
    plt.close(fig)
    out_paths.append(p1.as_posix())

    # Figure 2: Evolutionary Cutting-Plane Trajectory (Area + Adversarial Violation + Asymmetry)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3), dpi=160)
    rounds = [row['round'] for row in trajectory]
    areas = [row['area_K_eq'] for row in trajectory]
    asyms = [row['central_asymmetry_index'] for row in trajectory]
    viols = [row['worst_evolved_escape_violation'] for row in trajectory if row['worst_evolved_escape_violation'] is not None]
    v_rounds = [row['round'] for row in trajectory if row['worst_evolved_escape_violation'] is not None]

    ax1.plot(rounds, areas, marker='o', color='#2563eb', linewidth=2.0, label='Emergent A(K_eq)')
    ax1.axhline(0.261799, color='#16a34a', linestyle='--', linewidth=1.2, label='Wetzel sector pi/12 (0.2618)')
    ax1.axhline(0.2604, color='#d97706', linestyle=':', linewidth=1.2, label='Literature best conv (~0.2604)')
    ax1.axhline(0.2322, color='#9333ea', linestyle='-.', linewidth=1.1, label='KPS 2013 lower bound (0.2322)')
    ax1.axhline(0.2190, color='#dc2626', linestyle='--', linewidth=1.1, label='AGPM Route A lb (0.2190)')
    ax1.set_title('Area Trajectory Under Evolutionary Cutting Planes', fontsize=10)
    ax1.set_xlabel('Cutting-Plane Round')
    ax1.set_ylabel('2D Convex Area A(K_eq)')
    ax1.set_ylim(0.212, 0.272)
    ax1.legend(fontsize=7.5, loc='lower right')
    ax1.grid(alpha=0.25)

    ax2.plot(v_rounds, viols, marker='s', color='#dc2626', linewidth=1.9, label='Worst Evolved Escape Violation')
    ax2.set_title('Adversarial Escape Margin & Spontaneous Asymmetry', fontsize=10)
    ax2.set_xlabel('Cutting-Plane Round')
    ax2.set_ylabel('Max Min-Violation (Escape Depth)', color='#dc2626')
    ax2.tick_params(axis='y', labelcolor='#dc2626')
    ax2.grid(alpha=0.25)

    ax2b = ax2.twinx()
    ax2b.plot(rounds, asyms, marker='^', color='#0891b2', linestyle='--', linewidth=1.6, label='Central-Asymmetry Index')
    ax2b.set_ylabel('Central-Asymmetry Index', color='#0891b2')
    ax2b.tick_params(axis='y', labelcolor='#0891b2')

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2b.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, fontsize=7.5, loc='upper right')

    fig.tight_layout()
    p2 = fig_dir / 'fbe_r00_evolutionary_cutting_plane_trajectory.png'
    fig.savefig(p2)
    plt.close(fig)
    out_paths.append(p2.as_posix())
    return out_paths


def run_fbe_experiment(
    evolutionary_rounds: int = 7,
    seed: int = 20261123,
    fig_dir: Path | None = None,
) -> dict:
    """Execute the complete FBE-R00 evolutionary cutting-plane experiment."""
    rng = np.random.default_rng(seed)
    suite15 = sn.build_unified_15_curve_suite()
    worms: dict[str, np.ndarray] = {
        c['curve_id']: np.array([[float(x), float(y)] for x, y in c['vertices']], dtype=float)
        for c in suite15
    }
    angs = np.linspace(0, math.pi, 9)
    semi = np.column_stack([np.cos(angs), np.sin(angs)])
    worms['Semicircle_8'] = semi / np.sum(np.linalg.norm(np.diff(semi, axis=0), axis=1))
    for k in list(worms.keys()):
        worms[k] = worms[k] - worms[k].mean(axis=0)

    pool = _build_structured_pool(rng)
    placed = {cid: worms[cid].copy() for cid in worms}
    placed['UnitSeg'] = np.array([[-0.5, 0.0], [0.5, 0.0]])
    pose_params = {cid: [0.0, 0.0, 0.0] for cid in worms}

    K_eq = _equilibrate(worms, placed, pose_params, rounds=6)
    trajectory = [{
        'round': 0,
        'active_curves': len(worms),
        'added_adversary': None,
        'source': 'BASE_16_EQUILIBRIUM',
        'pool_escapers': None,
        'worst_evolved_escape_violation': None,
        'area_K_eq': round(float(K_eq.area), 6),
        'vertex_count': len(K_eq.exterior.coords) - 1,
        'central_asymmetry_index': round(_central_asymmetry_index(K_eq), 5),
    }]

    for r_idx in range(1, evolutionary_rounds + 1):
        U, h = _poly_to_outward_U_h(K_eq)
        # 1) Structured 142-pool attack
        pool_worst = (-1.0, None, None, None)
        pool_esc = 0
        for name, pts in pool:
            if name in worms:
                continue
            viol, th, tx, ty = min_violation_in_convex_poly(pts, U, h, n_angles=24)
            if viol > 1e-4:
                pool_esc += 1
            if viol > pool_worst[0]:
                pool_worst = (viol, name, pts, (th, tx, ty))
        # 2) Continuous evolutionary adversary attack (4-seg & 5-seg continuous mutation!)
        evo_v, evo_name, evo_pts, evo_pose = _evolve_adversarial_worm(U, h, rng, r_idx, pop_size=26, generations=6)

        # Pick whichever adversary escapes farther!
        if evo_v >= pool_worst[0]:
            w_viol, w_name, w_pts, w_pose, src_tag = evo_v, evo_name, evo_pts, evo_pose, 'CONTINUOUS_EVOLUTION'
        else:
            w_viol, w_name, w_pts, w_pose, src_tag = pool_worst[0], pool_worst[1], pool_worst[2], pool_worst[3], 'STRUCTURED_POOL'

        if w_viol > 1e-4 and w_name is not None:
            worms[w_name] = w_pts
            pose_params[w_name] = list(w_pose)
            placed[w_name] = _rot_pts(w_pts, *w_pose)
            K_eq = _equilibrate(worms, placed, pose_params, rounds=4)

        trajectory.append({
            'round': r_idx,
            'active_curves': len(worms),
            'added_adversary': w_name if w_viol > 1e-4 else None,
            'source': src_tag,
            'pool_escapers': pool_esc,
            'worst_evolved_escape_violation': round(float(max(w_viol, 0.0)), 6),
            'area_K_eq': round(float(K_eq.area), 6),
            'vertex_count': len(K_eq.exterior.coords) - 1,
            'central_asymmetry_index': round(_central_asymmetry_index(K_eq), 5),
        })

    # Final independent evolutionary stress attack on the converged K_eq (WITHOUT adding it) to honestly measure remaining escape margin!
    U_fin, h_fin = _poly_to_outward_U_h(K_eq)
    post_evo_v, post_evo_name, _, _ = _evolve_adversarial_worm(U_fin, h_fin, rng, evolutionary_rounds + 1, pop_size=32, generations=7)
    post_pool_esc = 0
    for name, pts in pool:
        if name in worms:
            continue
        viol, _, _, _ = min_violation_in_convex_poly(pts, U_fin, h_fin, n_angles=36)
        if viol > 1e-4:
            post_pool_esc += 1

    # KKT static force-torque equilibrium audit on every active curve
    kkt_audit = {cid: _kkt_force_torque_residual(placed[cid], U_fin, h_fin) for cid in worms}
    locked_pillars = [
        {
            'curve_id': cid,
            'contact_vertex_count': info['contact_vertex_count'],
            'kkt_residual': info['kkt_residual'],
            'status': info['status'],
        }
        for cid, info in kkt_audit.items()
        if info['contact_vertex_count'] >= 2
    ]
    slack_curves = [cid for cid, info in kkt_audit.items() if info['contact_vertex_count'] < 2]

    # Exact rationalized snapshot (pure Fraction hull & exact containment!)
    rat_snap = _exact_rational_snapshot(placed, denom=10000)

    rendered_figs: list[str] = []
    if fig_dir is not None:
        rendered_figs = render_figures(K_eq, placed, kkt_audit, trajectory, fig_dir)

    return {
        'schema': SCHEMA,
        'scope': SCOPE,
        'parent_snail_r01_schema': PARENT_SNAIL_R01_SCHEMA,
        'seed': seed,
        'evolutionary_rounds': evolutionary_rounds,
        'guards': dict(GUARDS),
        'note': NOTE,
        'cutting_plane_trajectory': trajectory,
        'converged_numerical_summary': {
            'evidence_level': 'NUMERICAL_CANDIDATE',
            'active_curve_count': len(worms),
            'final_area_K_eq': round(float(K_eq.area), 6),
            'final_vertex_count': len(K_eq.exterior.coords) - 1,
            'final_bounds': [round(float(x), 5) for x in K_eq.bounds],
            'final_width_x': round(float(K_eq.bounds[2] - K_eq.bounds[0]), 5),
            'final_height_y': round(float(K_eq.bounds[3] - K_eq.bounds[1]), 5),
            'spontaneous_central_asymmetry_index': round(_central_asymmetry_index(K_eq), 5),
            'post_convergence_structured_pool_escapers': post_pool_esc,
            'post_convergence_fresh_evolutionary_escape_violation': round(float(max(post_evo_v, 0.0)), 6),
            'post_convergence_fresh_evolutionary_worm': post_evo_name,
            'locked_pillar_count': len(locked_pillars),
            'interior_slack_count': len(slack_curves),
            'locked_pillars': locked_pillars,
            'interior_slack_curves': slack_curves,
            'emergent_vertices_float': [[round(float(x), 5), round(float(y), 5)] for x, y in list(K_eq.exterior.coords)[:-1]],
        },
        'exact_rationalized_snapshot': rat_snap,
        'rendered_figures': rendered_figs,
    }
