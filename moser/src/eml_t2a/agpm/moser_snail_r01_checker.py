"""Independent pure-stdlib mathematical verifier for AGPM x Moser SNAIL-R01.

STRICT ISOLATION RULE:
- NEVER imports moser_snail_r01_core, moser_snail_r01_prover, or any other
  AGPM core/prover module.
- NEVER imports shapely, numpy, or matplotlib, and NEVER calls float().
- Independently verifies in 100% exact Fraction arithmetic:
  1. Schema, scope, and strict anti-overclaim GUARDS.
  2. All 15 unit-length curves (exact Cayley reconstruction, arc length == 1,
     segment Euclidean lengths, pairwise SE(2) non-congruence, and exact
     closure + 4-fold symmetry + circumradius^2 = 9/320 < (17/100)^2 +
     inradius 3/20 of ClosedOct_P1).
  3. Exhaustive all-SE(2) quadtree UNSAT certificates for all 3 R00 snail
     outer grids (direct_coil, single_fold_coil, two_fold_coil):
       - Angle slices partition [0, 1] completely (covering [0, pi/2] = full
         SO(2) by exact 4-fold symmetry of ClosedOct_P1).
       - Translation box covers [xmin + 3/20, xmax - 3/20] x [ymin + 3/20, ymax - 3/20].
       - In EVERY slice, quadtree leaves are pairwise disjoint (no ancestor
         conflict) AND sum(4^-depth) == 1 (ZERO gaps in continuous R^2!).
       - Every leaf's witness vertex has exact dist_sq > (R_ub*dtheta + dx + dy)^2
         to the entire conservative outer grid K_outer!
  4. Exact algebraic W_rat Wetzel circumscriber (< 11/42) and simultaneous
     15/15 exact rational halfplane containment inside K_{h_cert_grid_ub}.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-snail-r01-hypothesis-audit-and-unsat-v1'
SCOPE = 'EXACT_RATIONAL_ALL_SE2_SNAIL_UNSAT_AND_FAIR_BUDGET_HYPOTHESIS_EVALUATION'
PARENT_ADS_R04_SCHEMA = 'agpm-moser-ads-r04-asymmetric-wetzel-sector-sections-v1'

REQUIRED_FALSE_GUARDS = (
    'single_fold_snail_globally_optimal_proved',
    'snail_universality_over_all_W1_proved',
    'unconditional_self_contained_W_rat_universality_proved',
    'nonconvex_moser_global_optimum_proved',
    'convex_moser_global_optimum_proved',
    'unique_moser_shape_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'exact_rational_all_se2_unsat_for_r00_snails_proved',
    'exact_rational_15_curve_suite_noncongruent_certified',
    'exact_rational_15_of_15_fit_in_W_rat_certified',
    'fair_fixed_budget_single_fold_beats_0_and_2_fold_numerically',
    'asymmetric_W_rat_beats_all_tested_snails_on_15_curve_suite',
)


@dataclass(frozen=True)
class CheckResult:
    accepted: bool
    verdict: str
    detail: str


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


def _q(s: str) -> F:
    if not isinstance(s, str) or '/' not in s:
        raise ValueError(f'malformed rational string: {s!r}')
    a, b = s.split('/', 1)
    q = F(int(a), int(b))
    if f'{q.numerator}/{q.denominator}' != s:
        raise ValueError(f'non-canonical rational serialization: {s!r}')
    return q


def _cayley(t: F) -> tuple[F, F]:
    d = F(1) + t * t
    c, s = (F(1) - t * t) / d, (F(2) * t) / d
    if c * c + s * s != F(1):
        raise ValueError('Cayley orthogonality violated')
    return c, s


def _rot(u: tuple[F, F], v: tuple[F, F]) -> tuple[F, F]:
    return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])


def _dot(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[0] + a[1] * b[1]


def _cross(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[1] - a[1] * b[0]


def _dist_sq(a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _floor_f(q: F) -> int:
    return q.numerator // q.denominator


def _intersect_lines(n: tuple[F, F], h: F, m: tuple[F, F], k: F) -> tuple[F, F]:
    det = n[0] * m[1] - n[1] * m[0]
    if det == 0:
        raise ValueError('parallel support lines')
    return ((h * m[1] - n[1] * k) / det, (n[0] * k - h * m[0]) / det)


def _polygon_from_supports(normals: list[tuple[F, F]], rhs: list[F]) -> tuple[list[tuple[F, F]], F]:
    nf = len(normals)
    pts = [_intersect_lines(normals[i - 1], rhs[i - 1], normals[i], rhs[i]) for i in range(nf)]
    for i, n in enumerate(normals):
        if _dot(n, pts[i]) != rhs[i] or _dot(n, pts[(i + 1) % nf]) != rhs[i]:
            raise ValueError(f'facet {i} inactive')
        if any(_dot(n, p) > rhs[i] for p in pts):
            raise ValueError(f'facet {i} violates containment')
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % nf]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
            raise ValueError(f'vertex {i} not strictly convex')
    area = sum(
        (pts[i][0] * pts[(i + 1) % nf][1] - pts[i][1] * pts[(i + 1) % nf][0] for i in range(nf)),
        F(0),
    ) / F(2)
    if area <= 0:
        raise ValueError('nonpositive area')
    return pts, area


def _is_strictly_outside_grid(
    px: F,
    py: F,
    rad: F,
    occ: set[tuple[int, int]],
    g_den: int,
) -> bool:
    spx, spy, srad = px * g_den, py * g_den, rad * g_den
    srad_sq = srad * srad
    ix_lo, ix_hi = _floor_f(spx - srad) - 1, _floor_f(spx + srad) + 1
    iy_lo, iy_hi = _floor_f(spy - srad) - 1, _floor_f(spy + srad) + 1
    for ix in range(ix_lo, ix_hi + 1):
        for iy in range(iy_lo, iy_hi + 1):
            if (ix, iy) not in occ:
                continue
            dx = ix - spx if spx < ix else (spx - (ix + 1) if spx > ix + 1 else F(0))
            dy = iy - spy if spy < iy else (spy - (iy + 1) if spy > iy + 1 else F(0))
            if dx * dx + dy * dy <= srad_sq:
                return False
    return True


def verify(cert: dict) -> CheckResult:
    try:
        if not isinstance(cert, dict):
            return CheckResult(False, 'REJECTED', 'certificate must be a JSON object')
        if cert.get('schema') != SCHEMA or cert.get('scope') != SCOPE:
            return CheckResult(False, 'REJECTED', 'schema or scope mismatch')
        if cert.get('parent_ads_r04_schema') != PARENT_ADS_R04_SCHEMA:
            return CheckResult(False, 'REJECTED', 'parent_ads_r04_schema mismatch')

        # 1. Anti-overclaim guards
        guards = cert.get('guards')
        if not isinstance(guards, dict):
            return CheckResult(False, 'REJECTED', 'missing guards')
        for k in REQUIRED_FALSE_GUARDS:
            if guards.get(k) is not False:
                return CheckResult(False, 'REJECTED', f'guard {k} promoted to non-false')
        for k in REQUIRED_TRUE_GUARDS:
            if guards.get(k) is not True:
                return CheckResult(False, 'REJECTED', f'guard {k} is not true')

        # 2. Verify all 15 unit-length curves & pairwise SE(2) non-congruence
        suite = cert['curve_suite_15']
        curves_raw = suite['curves']
        if not isinstance(curves_raw, list) or len(curves_raw) != suite['count'] or len(curves_raw) != 15:
            return CheckResult(False, 'REJECTED', 'expected exactly 15 curves in curve_suite_15')
        seen_sigs: set[tuple] = set()
        curve_map: dict[str, dict] = {}
        for cr in curves_raw:
            cid = cr['curve_id']
            if cid in curve_map:
                return CheckResult(False, 'REJECTED', f'duplicate curve_id {cid}')
            lengths = tuple(_q(x) for x in cr['lengths'])
            turns = tuple(_q(x) for x in cr['turn_params'])
            if len(turns) != len(lengths) - 1 or any(l <= 0 for l in lengths) or sum(lengths, F(0)) != F(1):
                return CheckResult(False, 'REJECTED', f'curve {cid} fails unit length 1')
            dirs = [(F(1), F(0))]
            for t in turns:
                dirs.append(_rot(dirs[-1], _cayley(t)))
            verts = [(F(0), F(0))]
            for l, u in zip(lengths, dirs):
                verts.append((verts[-1][0] + l * u[0], verts[-1][1] + l * u[1]))
            if [(_q(v[0]), _q(v[1])) for v in cr['vertices']] != verts:
                return CheckResult(False, 'REJECTED', f'curve {cid} vertices mismatch')
            for i in range(len(lengths)):
                if _dist_sq(verts[i], verts[i + 1]) != lengths[i] * lengths[i]:
                    return CheckResult(False, 'REJECTED', f'curve {cid} segment {i} length mismatch')
            fwd_turns = tuple((_dot(dirs[i], dirs[i + 1]), _cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
            rev_lengths = tuple(reversed(lengths))
            rev_turns = tuple((c, -s) for c, s in reversed(fwd_turns))
            sig_key = min((lengths, fwd_turns), (rev_lengths, rev_turns))
            if sig_key in seen_sigs:
                return CheckResult(False, 'REJECTED', f'curve {cid} SE(2)-congruent duplicate')
            seen_sigs.add(sig_key)
            ep_sq = _dist_sq(verts[0], verts[-1])
            if ep_sq != _q(cr['signature']['endpoint_dist_sq']):
                return CheckResult(False, 'REJECTED', f'curve {cid} endpoint_dist_sq mismatch')
            curve_map[cid] = {'verts': verts, 'dirs': dirs}

        # Verify ClosedOct_P1 closure, exact 4-fold symmetry, inradius 3/20, and max_r_sq = 9/320
        if 'ClosedOct_P1' not in curve_map:
            return CheckResult(False, 'REJECTED', 'ClosedOct_P1 missing from curve suite')
        oct_verts = curve_map['ClosedOct_P1']['verts']
        oct_dirs = curve_map['ClosedOct_P1']['dirs']
        if oct_verts[-1] != oct_verts[0] or len(oct_verts) != 9:
            return CheckResult(False, 'REJECTED', 'ClosedOct_P1 not an 8-vertex closed polygon')
        distinct_oct = oct_verts[:-1]
        oct_cx = sum((v[0] for v in distinct_oct), F(0)) / F(8)
        oct_cy = sum((v[1] for v in distinct_oct), F(0)) / F(8)
        oct_centered = [(v[0] - oct_cx, v[1] - oct_cy) for v in distinct_oct]
        oct_set = set(oct_centered)
        if not all((-y, x) in oct_set for x, y in oct_centered):
            return CheckResult(False, 'REJECTED', 'ClosedOct_P1 fails exact 4-fold symmetry')
        # Verify exact inscribed disk radius 3/20 on all 8 edges
        for j in range(8):
            ux, uy = oct_dirs[j]
            nx, ny = uy, -ux
            d0 = nx * (distinct_oct[j][0] - oct_cx) + ny * (distinct_oct[j][1] - oct_cy)
            if d0 != F(3, 20):
                return CheckResult(False, 'REJECTED', f'ClosedOct_P1 edge {j} distance != 3/20')
        oct_max_r_sq = max(x * x + y * y for x, y in oct_centered)
        if oct_max_r_sq != F(9, 320):
            return CheckResult(False, 'REJECTED', 'ClosedOct_P1 max_r_sq != 9/320')

        # 3. Independently verify ALL THREE exhaustive all-SE(2) quadtree UNSAT certificates
        unsat_list = cert['r00_snail_all_se2_unsat_certificates']
        if not isinstance(unsat_list, list) or len(unsat_list) != 3:
            return CheckResult(False, 'REJECTED', 'expected 3 R00 snail UNSAT certificates')
        seen_modes: set[str] = set()
        total_verified_leaves = 0
        for uc in unsat_list:
            mode = uc['mode']
            seen_modes.add(mode)
            if uc.get('counterexample_curve_id') != 'ClosedOct_P1':
                return CheckResult(False, 'REJECTED', f'unexpected counterexample curve for {mode}')
            if [_q(uc['oct_center'][0]), _q(uc['oct_center'][1])] != [oct_cx, oct_cy]:
                return CheckResult(False, 'REJECTED', f'oct_center mismatch for {mode}')
            r_ub = _q(uc['oct_radius_ub'])
            inrad = _q(uc['oct_inradius'])
            if _q(uc['oct_max_radius_sq']) != oct_max_r_sq or not (oct_max_r_sq < r_ub * r_ub) or inrad != F(3, 20):
                return CheckResult(False, 'REJECTED', f'oct radius bounds invalid for {mode}')

            og = uc['outer_grid']
            g_den = int(og['grid_denom'])
            if g_den <= 0 or len(og['occupied_cells']) != og['occupied_count'] or og['occupied_count'] < 1:
                return CheckResult(False, 'REJECTED', f'outer_grid malformed for {mode}')
            ix0, iy0, ix1, iy1 = [int(z) for z in og['bbox_int']]
            occ: set[tuple[int, int]] = set()
            for a, b in og['occupied_cells']:
                ia, ib = int(a), int(b)
                if not (ix0 <= ia < ix1 and iy0 <= ib < iy1):
                    return CheckResult(False, 'REJECTED', f'occupied cell outside bbox for {mode}')
                occ.add((ia, ib))
            if len(occ) != og['occupied_count'] or _q(og['outer_grid_area_exact']) != F(len(occ), g_den * g_den):
                return CheckResult(False, 'REJECTED', f'outer_grid area/uniqueness mismatch for {mode}')

            step = F(1, g_den)
            cx0_exp, cx1_exp = ix0 * step + inrad, ix1 * step - inrad
            cy0_exp, cy1_exp = iy0 * step + inrad, iy1 * step - inrad
            if [_q(x) for x in uc['center_search_box']] != [cx0_exp, cy0_exp, cx1_exp, cy1_exp]:
                return CheckResult(False, 'REJECTED', f'center_search_box mismatch for {mode}')
            wx, wy = cx1_exp - cx0_exp, cy1_exp - cy0_exp

            slices = uc['angle_slices']
            n_t = int(uc['angle_slice_count'])
            if len(slices) != n_t or n_t < 1:
                return CheckResult(False, 'REJECTED', f'angle_slices count mismatch for {mode}')
            prev_tb = F(0)
            mode_leaves = 0
            for idx, sl in enumerate(slices):
                if sl['slice_idx'] != idx:
                    return CheckResult(False, 'REJECTED', f'slice_idx order mismatch for {mode}')
                ta, tb, tm = _q(sl['t_a']), _q(sl['t_b']), _q(sl['t_mid'])
                if ta != prev_tb or tb <= ta or tm != (ta + tb) / F(2):
                    return CheckResult(False, 'REJECTED', f'angle slice {idx} partition gap/mismatch for {mode}')
                prev_tb = tb
                dtheta_exp = (tb - ta) / (F(1) + ta * ta)
                if _q(sl['dtheta_ub']) != dtheta_exp:
                    return CheckResult(False, 'REJECTED', f'dtheta_ub mismatch in slice {idx} for {mode}')
                rot_margin = r_ub * dtheta_exp
                c_r, s_r = _cayley(tm)
                rverts = [(c_r * vx - s_r * vy, s_r * vx + c_r * vy) for vx, vy in oct_centered]

                leaves = sl['quadtree_leaves']
                if len(leaves) != sl['leaf_count'] or len(leaves) < 1:
                    return CheckResult(False, 'REJECTED', f'leaf_count mismatch in slice {idx} for {mode}')
                # Sort by depth ascending to detect any ancestor/descendant overlap in O(N*depth)
                leaves_sorted = sorted((int(lv[0]), int(lv[1]), int(lv[2]), int(lv[3])) for lv in leaves)
                seen_nodes: set[tuple[int, int, int]] = set()
                area_sum = F(0)
                for d, qx, qy, w_idx in leaves_sorted:
                    scale_d = 1 << d
                    if d < 0 or not (0 <= qx < scale_d and 0 <= qy < scale_d) or not (0 <= w_idx < 8):
                        return CheckResult(False, 'REJECTED', f'invalid quadtree leaf in {mode} slice {idx}')
                    for anc_d in range(d + 1):
                        shift = d - anc_d
                        if (anc_d, qx >> shift, qy >> shift) in seen_nodes:
                            return CheckResult(False, 'REJECTED', f'overlapping quadtree leaves in {mode} slice {idx}')
                    seen_nodes.add((d, qx, qy))
                    area_sum += F(1, 1 << (2 * d))

                    x0 = cx0_exp + wx * F(qx, scale_d)
                    x1 = cx0_exp + wx * F(qx + 1, scale_d)
                    y0 = cy0_exp + wy * F(qy, scale_d)
                    y1 = cy0_exp + wy * F(qy + 1, scale_d)
                    tx, ty = (x0 + x1) / F(2), (y0 + y1) / F(2)
                    dx, dy = (x1 - x0) / F(2), (y1 - y0) / F(2)
                    dmax = rot_margin + dx + dy
                    vx, vy = rverts[w_idx]
                    if not _is_strictly_outside_grid(vx + tx, vy + ty, dmax, occ, g_den):
                        return CheckResult(
                            False,
                            'REJECTED',
                            f'UNSAT exclusion failed on {mode} slice {idx} leaf {(d, qx, qy)} witness {w_idx}',
                        )
                if area_sum != F(1):
                    return CheckResult(False, 'REJECTED', f'quadtree tiling incomplete (sum={area_sum}) in {mode} slice {idx}')
                mode_leaves += len(leaves)
            if prev_tb != F(1):
                return CheckResult(False, 'REJECTED', f'angle slices do not cover [0, 1] for {mode}')
            if mode_leaves != uc['total_pruned_quadtree_leaves']:
                return CheckResult(False, 'REJECTED', f'total_pruned_quadtree_leaves mismatch for {mode}')
            total_verified_leaves += mode_leaves

        if seen_modes != {'direct_coil', 'single_fold_coil', 'two_fold_coil'}:
            return CheckResult(False, 'REJECTED', f'unexpected UNSAT mode set {seen_modes}')

        # 4. Independently verify W_rat (< 11/42) and exact 15/15 curve containment
        w15 = cert['w_rat_15_curve_exact_certificate']
        wc = w15['wetzel_sector_circumscriber']
        tw = _q(wc['wedge_cayley_t'])
        cw, sw = _cayley(tw)
        diff = F(2) - sw / cw
        if not (cw > 0 and sw > 0 and diff > 0 and diff * diff < F(3)):
            return CheckResult(False, 'REJECTED', 'W_rat wedge angle proof invalid')
        arc_ts = [_q(t) for t in wc['arc_tangent_cayley_ts']]
        exp_normals = [(-sw, -cw)] + [_cayley(t) for t in arc_ts] + [(-sw, cw)]
        s0 = [_q(x) for x in w15['s0_radial']]
        s1 = [_q(x) for x in w15['s1_W_rat']]
        if s1 != [F(0)] + [F(1)] * len(arc_ts) + [F(0)] or len(s0) != len(exp_normals):
            return CheckResult(False, 'REJECTED', 'W_rat supports mismatch')
        _, area_w = _polygon_from_supports(exp_normals, s1)
        if area_w != _q(w15['area_W_rat_exact']) or not (area_w < F(11, 42)):
            return CheckResult(False, 'REJECTED', 'W_rat area mismatch or not below 11/42')

        h_cert = _q(w15['h_cert_grid_ub_gamma_15'])
        if not (F(0) < h_cert < F(1)):
            return CheckResult(False, 'REJECTED', 'W_rat h_cert_grid_ub out of (0, 1)')
        s_crit = [(F(1) - h_cert) * a + h_cert * b for a, b in zip(s0, s1)]
        _, area_crit = _polygon_from_supports(exp_normals, s_crit)
        if area_crit != _q(w15['area_at_h_cert']) or not (area_crit < F(11, 42)) or w15.get('strictly_below_11_over_42') is not True:
            return CheckResult(False, 'REJECTED', 'W_rat area_at_h_cert invalid')

        placements = w15['placements']
        if len(placements) != 15:
            return CheckResult(False, 'REJECTED', 'expected 15 curve placements in W_rat')
        seen_cids: set[str] = set()
        max_h = F(0)
        for pl in placements:
            cid = pl['curve_id']
            if cid not in curve_map or cid in seen_cids:
                return CheckResult(False, 'REJECTED', f'invalid or duplicate W_rat placement {cid}')
            seen_cids.add(cid)
            t = _q(pl['cayley_t'])
            c_r, s_r = _cayley(t)
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            exp_pverts = [(c_r * vx - s_r * vy + tx, s_r * vx + c_r * vy + ty) for vx, vy in curve_map[cid]['verts']]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pverts:
                return CheckResult(False, 'REJECTED', f'W_rat placed_vertices mismatch for {cid}')
            h_ci = _q(pl['h_certified_grid_ub'])
            if not (F(0) <= h_ci <= h_cert):
                return CheckResult(False, 'REJECTED', f'W_rat h_certified out of range for {cid}')
            s_ci = [(F(1) - h_ci) * a + h_ci * b for a, b in zip(s0, s1)]
            for k in range(len(exp_normals)):
                sup_k = max(_dot(exp_normals[k], v) for v in exp_pverts)
                if sup_k > s_ci[k] or sup_k > s_crit[k]:
                    return CheckResult(False, 'REJECTED', f'W_rat halfplane violated for {cid} at facet {k}')
            if h_ci > max_h:
                max_h = h_ci
        if max_h != h_cert:
            return CheckResult(False, 'REJECTED', 'W_rat h_cert_grid_ub != max(h_certified)')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_SNAIL_R01',
            (
                f'independently verified 15 SE(2)-distinct unit curves, '
                f'3 exhaustive all-SE(2) quadtree UNSAT proofs ({total_verified_leaves} total leaves) '
                f'for R00 snails vs ClosedOct_P1, and exact 15/15 W_rat fit (< 11/42)'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
