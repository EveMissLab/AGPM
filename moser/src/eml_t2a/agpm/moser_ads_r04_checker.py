"""Independent mathematical verifier for AGPM x Moser x Anchor-Depth R04:
Asymmetric Wetzel-Sector-Enclosing Family & Quantifier-Separated Audit Bridge.

STRICT ISOLATION RULE:
This module NEVER imports moser_ads_r04_core, moser_ads_r04_prover,
moser_ads_r03_core, moser_ads_r03_prover, moser_ads_r02_core,
moser_ads_r02_prover, moser_kt_r01_core, or moser_kt_r01_prover.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-ads-r04-asymmetric-wetzel-sector-sections-v1'
SCOPE = 'EXACT_RATIONAL_ASYMMETRIC_WETZEL_SECTOR_FAMILY_AND_QUANTIFIER_SEPARATED_AUDIT_BRIDGE'
PARENT_ADS_R03_SCHEMA = 'agpm-moser-ads-r03-global-exclusion-forcing-capacity-v1'
PARENT_KT_R01_SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'

REQUIRED_FALSE_GUARDS = (
    'unconditional_self_contained_proof_of_wetzel_sector_proved',
    'h_star_continuous_gamma_12_proved',
    'h_star_all_W1_universality_at_h_cert_proved',
    'exact_moser_convex_constant_alpha_c_solved',
    'equality_shape_rigidity_unique_moser_cover_proved',
    'nonconvex_moser_global_optimum_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'exact_rational_arithmetic_only',
    'cloud_audit_r00_non_optimality_barrier_resolved_by_asymmetric_family',
    'wetzel_sector_strict_inclusion_in_W_rat_proved_algebraically',
    'W_rat_area_strictly_below_11_over_42_proved',
    'unconditional_all_se2_route_a_lower_bound_219_over_1000_carried',
    'unconditional_self_contained_upper_bound_R_univ_29_over_50_carried',
    'unconditional_route_a_area_exclusion_of_K_0_and_h_lb_proved',
    'finite_12_curve_simultaneous_fit_grid_ub_and_kt_r01_bridge_certified',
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


def _cross_o(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _dist_sq(a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _hull(points: list[tuple[F, F]]) -> list[tuple[F, F]]:
    pts = sorted(set(points))
    if len(pts) < 2:
        return pts
    low: list[tuple[F, F]] = []
    for p in pts:
        while len(low) >= 2 and _cross_o(low[-2], low[-1], p) <= 0:
            low.pop()
        low.append(p)
    high: list[tuple[F, F]] = []
    for p in reversed(pts):
        while len(high) >= 2 and _cross_o(high[-2], high[-1], p) <= 0:
            high.pop()
        high.append(p)
    return low[:-1] + high[:-1]


def _hull_area(points: list[tuple[F, F]]) -> F:
    h = _hull(points)
    if len(h) < 3:
        return F(0)
    n = len(h)
    return abs(sum((h[i][0] * h[(i + 1) % n][1] - h[i][1] * h[(i + 1) % n][0] for i in range(n)), F(0))) / F(2)


def _intersect_lines(n: tuple[F, F], h: F, m: tuple[F, F], k: F) -> tuple[F, F]:
    det = n[0] * m[1] - n[1] * m[0]
    if det == 0:
        raise ValueError('parallel support lines')
    return ((h * m[1] - n[1] * k) / det, (n[0] * k - h * m[0]) / det)


def _polygon_from_supports(
    normals: list[tuple[F, F]],
    rhs: list[F],
) -> tuple[list[tuple[F, F]], F]:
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
        raise ValueError('nonpositive polygon area')
    return pts, area


def _support_at_depth(s0: list[F], s1: list[F], h: F) -> list[F]:
    if not (F(0) <= h <= F(1)):
        raise ValueError('depth h outside [0, 1]')
    return [(F(1) - h) * a + h * b for a, b in zip(s0, s1)]


def _grid_multiplicity(curve_rects: list[list[tuple[F, F, F, F]]]) -> dict:
    xs_set: set[F] = set()
    ys_set: set[F] = set()
    for rects in curve_rects:
        for x0, y0, x1, y1 in rects:
            if x1 <= x0 or y1 <= y0:
                raise ValueError('degenerate box')
            xs_set.add(x0)
            xs_set.add(x1)
            ys_set.add(y0)
            ys_set.add(y1)
    xs = sorted(xs_set)
    ys = sorted(ys_set)
    xi = {x: i for i, x in enumerate(xs)}
    yi = {y: i for i, y in enumerate(ys)}
    nx, ny = len(xs) - 1, len(ys) - 1
    masks = [[0] * ny for _ in range(nx)]
    for ci, rects in enumerate(curve_rects):
        bit = 1 << ci
        for x0, y0, x1, y1 in rects:
            for ix in range(xi[x0], xi[x1]):
                row = masks[ix]
                for iy in range(yi[y0], yi[y1]):
                    row[iy] |= bit

    union = mass = excess = second = pair_sum = F(0)
    curve_areas = [F(0)] * len(curve_rects)
    for ix in range(nx):
        wx = xs[ix + 1] - xs[ix]
        row = masks[ix]
        for iy in range(ny):
            mask = row[iy]
            if mask == 0:
                continue
            dA = wx * (ys[iy + 1] - ys[iy])
            m = mask.bit_count()
            union += dA
            mass += m * dA
            excess += (m - 1) * dA
            second += (m * m) * dA
            pair_sum += (m * (m - 1) // 2) * dA
            tmp = mask
            while tmp:
                lsb = tmp & -tmp
                curve_areas[lsb.bit_length() - 1] += dA
                tmp ^= lsb

    return {
        'union': union,
        'mass': mass,
        'excess': excess,
        'second': second,
        'pair_sum': pair_sum,
        'curve_areas': curve_areas,
    }


def verify(cert: dict) -> CheckResult:
    try:
        if not isinstance(cert, dict):
            return CheckResult(False, 'REJECTED', 'certificate must be a JSON object')
        if cert.get('schema') != SCHEMA or cert.get('scope') != SCOPE:
            return CheckResult(False, 'REJECTED', 'schema or scope mismatch')
        if (
            cert.get('parent_ads_r03_schema') != PARENT_ADS_R03_SCHEMA
            or cert.get('parent_kt_r01_schema') != PARENT_KT_R01_SCHEMA
        ):
            return CheckResult(False, 'REJECTED', 'parent schema mismatch')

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

        # 2. Verify exact algebraic Wetzel 30-deg sector circumscriber W_rat
        wc = cert['wetzel_sector_circumscriber']
        if wc.get('universality_status') != 'CONDITIONAL_ON_PANRAKSA_WICHIRAMALA_2021_WETZEL_SECTOR':
            return CheckResult(False, 'REJECTED', 'W_rat universality_status must be explicitly conditional')
        tw = _q(wc['wedge_cayley_t'])
        cw, sw = _cayley(tw)
        if cw <= 0 or sw <= 0 or _q(wc['wedge_cos']) != cw or _q(wc['wedge_sin']) != sw:
            return CheckResult(False, 'REJECTED', 'W_rat wedge Cayley vector invalid')
        tan_w = sw / cw
        diff = F(2) - tan_w
        if (
            _q(wc['wedge_tan']) != tan_w
            or _q(wc['two_minus_tan_sq']) != diff * diff
            or not (diff > 0 and diff * diff < F(3))
            or wc.get('strictly_contains_30_deg_wedge') is not True
        ):
            return CheckResult(False, 'REJECTED', 'W_rat fails exact integer proof of angle > 15 deg')

        arc_ts = [_q(t) for t in wc['arc_tangent_cayley_ts']]
        if len(arc_ts) < 3 or _q(wc['arc_tangent_support']) != F(1):
            return CheckResult(False, 'REJECTED', 'W_rat arc tangents invalid')
        exp_normals = [(-sw, -cw)] + [_cayley(t) for t in arc_ts] + [(-sw, cw)]
        exp_s1 = [F(0)] + [F(1)] * len(arc_ts) + [F(0)]
        if wc['facet_count'] != len(exp_normals):
            return CheckResult(False, 'REJECTED', 'W_rat facet_count mismatch')
        v_w_exp, a_w_exp = _polygon_from_supports(exp_normals, exp_s1)
        if [(_q(p[0]), _q(p[1])) for p in wc['vertices_W_rat']] != v_w_exp:
            return CheckResult(False, 'REJECTED', 'vertices_W_rat mismatch')
        bench = _q(wc['audit_benchmark_11_over_42'])
        if (
            bench != F(11, 42)
            or _q(wc['area_W_rat_exact']) != a_w_exp
            or not (a_w_exp < bench)
            or _q(wc['area_margin_below_11_over_42']) != bench - a_w_exp
            or wc.get('strictly_beats_audit_11_over_42_barrier') is not True
        ):
            return CheckResult(False, 'REJECTED', 'W_rat fails strict < 11/42 area check')

        # 3. Verify 12-curve suite exact unit length & SE(2) non-congruence
        suite = cert['curve_suite']
        curves_raw = suite['curves']
        if not isinstance(curves_raw, list) or len(curves_raw) != suite['count'] or len(curves_raw) < 12:
            return CheckResult(False, 'REJECTED', 'invalid 12-curve suite count')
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
            curve_map[cid] = {'verts': verts, 'ep_sq': ep_sq}

        # 4. Re-verify carried Route A Broadworm4 minimum-width witness (> 219/500 => beta > 219/1000)
        bw_blk = cert['carried_route_a_broadworm4_witness']
        w_cert = _q(bw_blk['certified_w_min_lb'])
        beta_lb = _q(bw_blk['certified_beta_lb_strict'])
        if beta_lb != w_cert / F(2) or curve_map['UnitSeg']['ep_sq'] != F(1):
            return CheckResult(False, 'REJECTED', 'carried Route A beta/UnitSeg mismatch')
        wit = bw_blk['min_width_witness']
        if wit['curve_id'] != 'Broadworm4' or 'Broadworm4' not in curve_map:
            return CheckResult(False, 'REJECTED', 'Broadworm4 missing from witness or suite')
        h_bw = _hull(curve_map['Broadworm4']['verts'])
        if [(_q(p[0]), _q(p[1])) for p in wit['hull_vertices']] != h_bw:
            return CheckResult(False, 'REJECTED', 'Broadworm4 hull_vertices mismatch')
        m_bw = len(h_bw)
        min_w_sq = None
        for j, ew in enumerate(wit['edge_widths']):
            p0, p1 = h_bw[j], h_bw[(j + 1) % m_bw]
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            len_sq = dx * dx + dy * dy
            max_c = max(abs((q[0] - p0[0]) * dy - (q[1] - p0[1]) * dx) for q in h_bw)
            w_sq = (max_c * max_c) / len_sq
            if _q(ew['width_sq']) != w_sq:
                return CheckResult(False, 'REJECTED', f'Broadworm4 edge {j} width_sq mismatch')
            if min_w_sq is None or w_sq < min_w_sq:
                min_w_sq = w_sq
        if min_w_sq != _q(wit['min_width_sq']) or not (min_w_sq > w_cert * w_cert):
            return CheckResult(False, 'REJECTED', 'Broadworm4 min_width_sq bound failed')

        # 5. Re-verify carried self-contained R_univ proof & dual-status bounds ledger
        ru = cert['carried_self_contained_R_univ_proof']
        pi_lb = _q(ru['pi_lower_bound_archimedes'])
        d0 = _q(ru['split_d0'])
        w_ub = _q(ru['certified_universal_width_ub'])
        hx, hy = _q(ru['r_univ_half_x']), _q(ru['r_univ_half_y'])
        area_ru = F(4) * hx * hy
        if (
            not (F(3) < pi_lb <= F(223, 71))
            or hx != F(1, 2)
            or F(2) * hy != w_ub
            or not ((F(1) + d0) / pi_lb < w_ub)
            or not (F(1) - d0 * d0 < w_ub * w_ub)
            or _q(ru['r_univ_area_exact']) != area_ru
            or not (area_ru < pi_lb / F(4))
        ):
            return CheckResult(False, 'REJECTED', 'carried self-contained R_univ proof invalid')

        dsl = cert['dual_status_bounds_ledger']
        if (
            _q(dsl['self_contained_unconditional_lower_bound_strict']) != beta_lb
            or _q(dsl['self_contained_unconditional_upper_bound_R_univ']) != area_ru
            or _q(dsl['literature_conditional_upper_bound_W_rat']) != a_w_exp
            or _q(dsl['audit_benchmark_11_over_42']) != F(11, 42)
            or dsl.get('W_rat_beats_11_over_42') is not True
        ):
            return CheckResult(False, 'REJECTED', 'dual_status_bounds_ledger mismatch')

        # 6. Verify asymmetric monotone section family K_h anchored at K_1 = W_rat
        sf = cert['section_family']
        normals = [(_q(n[0]), _q(n[1])) for n in sf['normals']]
        s0 = [_q(x) for x in sf['s0']]
        s1 = [_q(x) for x in sf['s1']]
        if normals != exp_normals or s1 != exp_s1 or len(s0) != len(exp_normals):
            return CheckResult(False, 'REJECTED', 'section_family normals or s1 mismatch with W_rat')
        if any(a > b for a, b in zip(s0, s1)) or all(a == b for a, b in zip(s0, s1)):
            return CheckResult(False, 'REJECTED', 'section_family not strictly monotone')
        if max(b - a for a, b in zip(s0, s1)) != _q(sf['hausdorff_support_lipschitz']):
            return CheckResult(False, 'REJECTED', 'hausdorff_support_lipschitz mismatch')

        v0, a0 = _polygon_from_supports(normals, s0)
        _, a_half = _polygon_from_supports(normals, _support_at_depth(s0, s1, F(1, 2)))
        if (
            a0 != _q(sf['area_h0'])
            or a_half != _q(sf['area_h_half'])
            or a_w_exp != _q(sf['area_h1_W_rat'])
            or not (a0 < a_half < a_w_exp)
            or not (a0 < beta_lb)
        ):
            return CheckResult(False, 'REJECTED', 'section_family areas invalid or K_0 not below Route A bound')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h0']] != v0:
            return CheckResult(False, 'REJECTED', 'vertices_h0 mismatch')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h1_W_rat']] != v_w_exp:
            return CheckResult(False, 'REJECTED', 'vertices_h1_W_rat mismatch')

        # 7. Quantifier Layer 1: unconditional Route A area exclusion depth h_lb
        l1 = cert['quantifier_layer_1_unconditional_h_lb']
        h_lb = _q(l1['h_lb_unconditional_area_exclusion'])
        if not (F(0) < h_lb < F(1)) or _q(l1['route_a_area_strict_lb']) != beta_lb:
            return CheckResult(False, 'REJECTED', 'Layer 1 h_lb out of range or Route A bound mismatch')
        _, a_hlb_exp = _polygon_from_supports(normals, _support_at_depth(s0, s1, h_lb))
        if (
            _q(l1['area_at_h_lb_exact']) != a_hlb_exp
            or not (a_hlb_exp < beta_lb)
            or _q(l1['area_deficit_below_219_over_1000']) != beta_lb - a_hlb_exp
            or l1.get('excludes_all_h_le_h_lb_unconditionally') is not True
        ):
            return CheckResult(False, 'REJECTED', 'Layer 1 unconditional area exclusion check failed')

        # 8. Quantifier Layer 2: finite 12-curve simultaneous fit (grid UB)
        l2 = cert['quantifier_layer_2_finite_suite_grid_ub']
        h_cert = _q(l2['h_cert_grid_ub_gamma_12'])
        if not (h_lb < h_cert < F(1)):
            return CheckResult(False, 'REJECTED', 'h_cert_grid_ub violates h_lb < h_cert < 1')
        s_crit_exp = _support_at_depth(s0, s1, h_cert)
        if [_q(x) for x in l2['supports_at_h_cert']] != s_crit_exp:
            return CheckResult(False, 'REJECTED', 'supports_at_h_cert mismatch')
        v_crit_exp, a_crit_exp = _polygon_from_supports(normals, s_crit_exp)
        if [(_q(p[0]), _q(p[1])) for p in l2['vertices_at_h_cert']] != v_crit_exp:
            return CheckResult(False, 'REJECTED', 'vertices_at_h_cert mismatch')
        if (
            _q(l2['area_at_h_cert']) != a_crit_exp
            or _q(l2['area_ratio_vs_W_rat']) != a_crit_exp / a_w_exp
            or not (a_crit_exp < F(11, 42))
            or l2.get('strictly_below_11_over_42') is not True
        ):
            return CheckResult(False, 'REJECTED', 'area_at_h_cert invalid or not below 11/42')

        placements = l2['placements']
        if len(placements) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'Layer 2 placement count mismatch')
        seen_placed: dict[str, tuple[F, tuple[F, F]]] = {}
        max_h_seen = F(0)
        for pl in placements:
            cid = pl['curve_id']
            if cid not in curve_map or cid in seen_placed:
                return CheckResult(False, 'REJECTED', f'invalid or duplicate placement {cid}')
            t = _q(pl['cayley_t'])
            c_rot, s_rot = _cayley(t)
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            seen_placed[cid] = (t, (tx, ty))
            exp_pverts = [
                (c_rot * vx - s_rot * vy + tx, s_rot * vx + c_rot * vy + ty)
                for vx, vy in curve_map[cid]['verts']
            ]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pverts:
                return CheckResult(False, 'REJECTED', f'placed_vertices mismatch for {cid}')
            h_ci = _q(pl['h_certified_grid_ub'])
            if not (F(0) <= h_ci <= h_cert):
                return CheckResult(False, 'REJECTED', f'h_certified_grid_ub out of range for {cid}')
            s_ci = _support_at_depth(s0, s1, h_ci)
            claimed_sups = [_q(x) for x in pl['facet_supports']]
            if len(claimed_sups) != len(normals):
                return CheckResult(False, 'REJECTED', f'facet_supports length mismatch for {cid}')
            for k in range(len(normals)):
                sup_k = max(_dot(normals[k], v) for v in exp_pverts)
                if sup_k != claimed_sups[k] or sup_k > s_ci[k] or sup_k > s_crit_exp[k]:
                    return CheckResult(False, 'REJECTED', f'halfplane containment violated for {cid} at facet {k}')
            if h_ci > max_h_seen:
                max_h_seen = h_ci
        if max_h_seen != h_cert:
            return CheckResult(False, 'REJECTED', 'h_cert_grid_ub != max(h_certified_grid_ub)')
        binding_exp = [pl['curve_id'] for pl in placements if _q(pl['h_certified_grid_ub']) == h_cert]
        if l2['binding_curves'] != binding_exp:
            return CheckResult(False, 'REJECTED', 'binding_curves mismatch')

        # 9. KT-R01 overlap bridge at EXACT Layer 2 certified placements inside K_{h_cert_grid_ub}
        bridge = cert['kt_r01_overlap_bridge']
        delta = _q(bridge['delta'])
        h_sc = _q(bridge['half_side'])
        if delta <= 0 or h_sc <= 0 or F(2) * h_sc * h_sc > delta * delta:
            return CheckResult(False, 'REJECTED', 'bridge violates 2*h^2 <= delta^2')
        if len(bridge['placements']) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'bridge placement count mismatch')
        curve_rects: list[list[tuple[F, F, F, F]]] = []
        bridge_cids: list[str] = []
        for pl in bridge['placements']:
            cid = pl['curve_id']
            if cid not in seen_placed:
                return CheckResult(False, 'REJECTED', f'unknown curve {cid} in bridge')
            bridge_cids.append(cid)
            t = _q(pl['cayley_t'])
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            if (t, (tx, ty)) != seen_placed[cid]:
                return CheckResult(False, 'REJECTED', f'bridge placement diverges from K_h placement for {cid}')
            c_rot, s_rot = _cayley(t)
            exp_pverts = [
                (c_rot * vx - s_rot * vy + tx, s_rot * vx + c_rot * vy + ty)
                for vx, vy in curve_map[cid]['verts']
            ]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pverts:
                return CheckResult(False, 'REJECTED', f'bridge placed_vertices mismatch for {cid}')
            if len(pl['inner_boxes']) != pl['inner_box_count'] or len(pl['inner_boxes']) < 1:
                return CheckResult(False, 'REJECTED', f'bridge inner_box_count mismatch for {cid}')
            rects: list[tuple[F, F, F, F]] = []
            for b in pl['inner_boxes']:
                si = int(b['seg_idx'])
                alpha = _q(b['alpha'])
                if not (0 <= si < len(exp_pverts) - 1) or not (F(0) <= alpha <= F(1)):
                    return CheckResult(False, 'REJECTED', f'bridge box not on segment for {cid}')
                p0, p1 = exp_pverts[si], exp_pverts[si + 1]
                exp_cx = p0[0] + alpha * (p1[0] - p0[0])
                exp_cy = p0[1] + alpha * (p1[1] - p0[1])
                cx_b, cy_b = _q(b['center'][0]), _q(b['center'][1])
                if (cx_b, cy_b) != (exp_cx, exp_cy):
                    return CheckResult(False, 'REJECTED', f'bridge box center mismatch for {cid}')
                bh = _q(b['half_side'])
                if bh <= 0 or F(2) * bh * bh > delta * delta:
                    return CheckResult(False, 'REJECTED', f'bridge box half_side violates Euclidean bound for {cid}')
                rect = tuple(_q(x) for x in b['rect'])
                if rect != (cx_b - bh, cy_b - bh, cx_b + bh, cy_b + bh):
                    return CheckResult(False, 'REJECTED', f'bridge box rect mismatch for {cid}')
                rects.append(rect)
            curve_rects.append(rects)
        if len(set(bridge_cids)) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'duplicate curve_id in bridge')

        m_br = _grid_multiplicity(curve_rects)
        oc = bridge['overlap_certificate']
        u_c = _q(oc['union_area'])
        s_c = _q(oc['sum_areas'])
        e_c = _q(oc['double_counted_excess'])
        q_c = _q(oc['second_moment'])
        p_c = _q(oc['sum_pair_intersections'])
        cs_c = _q(oc['cs_lower_bound'])
        if (u_c, s_c, e_c, q_c, p_c) != (m_br['union'], m_br['mass'], m_br['excess'], m_br['second'], m_br['pair_sum']):
            return CheckResult(False, 'REJECTED', 'bridge overlap multiplicity mismatch')
        if s_c - e_c != u_c or q_c != s_c + F(2) * p_c or u_c * q_c < s_c * s_c:
            return CheckResult(False, 'REJECTED', 'bridge CS / inclusion-exclusion failed')
        if (s_c * s_c / q_c if q_c > 0 else F(0)) != cs_c:
            return CheckResult(False, 'REJECTED', 'bridge cs_lower_bound mismatch')
        for cid, ca in zip(bridge_cids, m_br['curve_areas']):
            if _q(oc['curve_areas'][cid]) != ca:
                return CheckResult(False, 'REJECTED', f'bridge curve_area mismatch for {cid}')

        ms = bridge['multiscale_clustering']
        rho = _q(ms['rho'])
        if rho <= delta:
            return CheckResult(False, 'REJECTED', 'bridge requires rho > delta')
        box_curves: dict[tuple[int, int], set[int]] = {}
        for ci, rects in enumerate(curve_rects):
            for x0, y0, x1, y1 in rects:
                bx0 = int(x0 // rho)
                bx1 = int((x1 - F(1, 10**9)) // rho)
                by0 = int(y0 // rho)
                by1 = int((y1 - F(1, 10**9)) // rho)
                for bx in range(bx0, bx1 + 1):
                    for by in range(by0, by1 + 1):
                        if min(x1, (bx + 1) * rho) > max(x0, bx * rho) and min(y1, (by + 1) * rho) > max(y0, by * rho):
                            box_curves.setdefault((bx, by), set()).add(ci)
        mults = [len(s) for s in box_curves.values()]
        if (
            len(box_curves) != ms['occupied_coarse_boxes']
            or (max(mults) if mults else 0) != ms['max_coarse_multiplicity']
            or sum(mults) != ms['coarse_mass_sum']
            or sum(x * x for x in mults) != ms['coarse_second_moment']
        ):
            return CheckResult(False, 'REJECTED', 'bridge multiscale rho clustering mismatch')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_ADS_R04',
            (
                f'verified 11-facet asymmetric W_rat (S_30deg subsetneq W_rat, area < 11/42), '
                f'Route A h_lb={l1["h_lb_unconditional_area_exclusion"]} < h_cert_grid_ub={l2["h_cert_grid_ub_gamma_12"]} < 1, '
                f'all {len(curve_map)} SE(2)-distinct curves placed below 11/42, and KT-R01 bridge'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
