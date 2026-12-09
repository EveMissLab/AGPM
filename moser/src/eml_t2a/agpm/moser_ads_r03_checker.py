"""Independent mathematical verifier for AGPM x Moser x Anchor-Depth R03:
Global Exclusion, Finite Forcing Capacity, and Escape-Length Scale Duality.

STRICT ISOLATION RULE:
This module NEVER imports moser_ads_r03_core, moser_ads_r03_prover,
moser_ads_r02_core, moser_ads_r02_prover, moser_kt_r01_core, or
moser_kt_r01_prover.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-ads-r03-global-exclusion-forcing-capacity-v1'
SCOPE = 'EXACT_RATIONAL_GLOBAL_EXCLUSION_FORCING_CAPACITY_ESCAPE_DUALITY_AND_R_UNIV_ANCHOR_DEPTH'
PARENT_ADS_R02_SCHEMA = 'agpm-moser-ads-r02-anchor-depth-critical-sections-v1'
PARENT_KT_R01_SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'

REQUIRED_FALSE_GUARDS = (
    'exact_moser_convex_constant_alpha_c_solved',
    'unconditional_all_W1_universality_at_h_cert_proved',
    'matching_global_lower_bound_beta_eq_a_star_proved',
    'equality_shape_rigidity_unique_moser_cover_proved',
    'nonconvex_moser_global_optimum_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'r02_anchor_box_and_scaling_verified',
    'exact_rational_arithmetic_only',
    'unconditional_all_se2_route_a_lower_bound_proved',
    'unconditional_global_route_b_area_escape_inequality_proved',
    'unconditional_non_circular_universal_cover_R_univ_proved',
    'non_circular_monotone_family_K_h_anchored_at_R_univ_certified',
    'finite_12_curve_simultaneous_fit_and_kt_r01_bridge_certified',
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
    n_f = len(normals)
    pts = [_intersect_lines(normals[i - 1], rhs[i - 1], normals[i], rhs[i]) for i in range(n_f)]
    for i, n in enumerate(normals):
        if _dot(n, pts[i]) != rhs[i] or _dot(n, pts[(i + 1) % n_f]) != rhs[i]:
            raise ValueError(f'facet {i} inactive')
        if any(_dot(n, p) > rhs[i] for p in pts):
            raise ValueError(f'facet {i} violates containment')
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n_f]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
            raise ValueError(f'vertex {i} not strictly convex')
    area = sum(
        (pts[i][0] * pts[(i + 1) % n_f][1] - pts[i][1] * pts[(i + 1) % n_f][0] for i in range(n_f)),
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
            cert.get('parent_ads_r02_schema') != PARENT_ADS_R02_SCHEMA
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

        # 2. R02 baseline exact geometry, compactness anchor box, and scaling
        r02 = cert['r02_baseline']
        t_pts = [(_q(p[0]), _q(p[1])) for p in r02['anchor_T_vertices']]
        if t_pts != [(F(0), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2))]:
            return CheckResult(False, 'REJECTED', 'R02 anchor T vertices mismatch')
        s_pts = [(F(-1, 2), F(0)), (F(1, 2), F(0))]
        rect_pts = [(F(-1, 2), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2))]
        if (
            _hull_area(t_pts) != _q(r02['anchor_T_area'])
            or _hull_area(t_pts) != F(1, 8)
            or _hull_area(t_pts + s_pts) != _q(r02['joint_T_and_S_area'])
            or _hull_area(t_pts + s_pts) != F(1, 4)
            or _hull_area(rect_pts) != _q(r02['rect_area'])
            or _hull_area(rect_pts) != F(1, 2)
        ):
            return CheckResult(False, 'REJECTED', 'R02 baseline exact areas mismatch')
        for sm in r02['compactness_anchor_box_samples']:
            pt = (_q(sm['point'][0]), _q(sm['point'][1]))
            h_sm = _hull(t_pts + [pt])
            a_sm = _hull_area(h_sm)
            if a_sm != _q(sm['hull_area']) or F(4) * a_sm != _q(sm['box_bound_4A']):
                return CheckResult(False, 'REJECTED', 'R02 compactness sample area/bound mismatch')
            if not all(abs(y) <= F(4) * a_sm and abs(x - F(1, 2)) <= F(4) * a_sm for x, y in h_sm):
                return CheckResult(False, 'REJECTED', 'R02 compactness anchor box violated')
            if sm.get('anchor_box_bounds_hold') is not True:
                return CheckResult(False, 'REJECTED', 'R02 anchor_box_bounds_hold not True')
        for sc in r02['scaling_invariance_checks']:
            lam = _q(sc['lambda'])
            base_a = _q(sc['base_area'])
            scaled_a = _q(sc['scaled_area'])
            if lam <= 0 or base_a != F(1, 4) or scaled_a != lam * lam * base_a or sc.get('area_ratio_equals_lambda_sq') is not True:
                return CheckResult(False, 'REJECTED', 'R02 scaling invariance check failed')

        # 3. Curve suite exact unit length & pairwise SE(2) non-congruence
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
                return CheckResult(False, 'REJECTED', f'curve {cid} fails exact unit length 1')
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
                    return CheckResult(False, 'REJECTED', f'curve {cid} segment {i} Euclidean length mismatch')
            fwd_turns = tuple((_dot(dirs[i], dirs[i + 1]), _cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
            rev_lengths = tuple(reversed(lengths))
            rev_turns = tuple((c, -s) for c, s in reversed(fwd_turns))
            sig_key = min((lengths, fwd_turns), (rev_lengths, rev_turns))
            if sig_key in seen_sigs:
                return CheckResult(False, 'REJECTED', f'curve {cid} is SE(2)-congruent to another curve')
            seen_sigs.add(sig_key)
            ep_sq = _dist_sq(verts[0], verts[-1])
            if ep_sq != _q(cr['signature']['endpoint_dist_sq']):
                return CheckResult(False, 'REJECTED', f'curve {cid} endpoint_dist_sq mismatch')
            curve_map[cid] = {'verts': verts, 'ep_sq': ep_sq}

        # 4. Unconditional R_univ cover proof (Cauchy + ellipse split with Archimedes pi > 223/71)
        ru = cert['unconditional_r_univ_cover']
        pi_lb = _q(ru['pi_lower_bound_archimedes'])
        # Require a conservative rational lower bound <= Archimedes' 223/71
        if not (F(3) < pi_lb <= F(223, 71)):
            return CheckResult(False, 'REJECTED', 'unsafe pi_lower_bound_archimedes')
        d0 = _q(ru['split_d0'])
        if not (F(0) < d0 < F(1)):
            return CheckResult(False, 'REJECTED', 'invalid split_d0')
        w_ub = _q(ru['certified_universal_width_ub'])
        hx = _q(ru['r_univ_half_x'])
        hy = _q(ru['r_univ_half_y'])
        if hx != F(1, 2) or F(2) * hy != w_ub:
            return CheckResult(False, 'REJECTED', 'R_univ half dimensions mismatch')
        cauchy_ub = (F(1) + d0) / pi_lb
        ellipse_sq_ub = F(1) - d0 * d0
        if (
            _q(ru['cauchy_branch_width_ub']) != cauchy_ub
            or _q(ru['ellipse_branch_width_sq_ub']) != ellipse_sq_ub
            or not (cauchy_ub < w_ub)
            or not (ellipse_sq_ub < w_ub * w_ub)
        ):
            return CheckResult(False, 'REJECTED', 'R_univ Cauchy/ellipse split proof invalid')
        area_ru = F(4) * hx * hy
        disk_lb = pi_lb / F(4)
        if (
            _q(ru['r_univ_area_exact']) != area_ru
            or _q(ru['anchor_disk_area_lb_archimedes']) != disk_lb
            or not (area_ru < disk_lb)
            or ru.get('strictly_beats_anchor_disk') is not True
        ):
            return CheckResult(False, 'REJECTED', 'R_univ area or disk comparison invalid')
        diag_exp = F(5, 13) * hx + F(12, 13) * hy
        if _q(ru['r_univ_diag_support_5_12_13']) != diag_exp:
            return CheckResult(False, 'REJECTED', 'R_univ 5-12-13 diagonal support mismatch')

        # 5. Section family K_h anchored at K_1 = R_univ
        sf = cert['section_family']
        normals = [(_q(n[0]), _q(n[1])) for n in sf['normals']]
        s0 = [_q(x) for x in sf['s0']]
        s1 = [_q(x) for x in sf['s1']]
        if len(normals) != 8 or len(s0) != 8 or len(s1) != 8:
            return CheckResult(False, 'REJECTED', 'section_family must have 8 facets')
        expected_s1 = [hx, diag_exp, hy, diag_exp, hx, diag_exp, hy, diag_exp]
        if s1 != expected_s1:
            return CheckResult(False, 'REJECTED', 'K_1 supports do not match certified R_univ')
        for k in range(8):
            nx, ny = normals[k]
            if nx * nx + ny * ny != F(1) or normals[(k + 4) % 8] != (-nx, -ny):
                return CheckResult(False, 'REJECTED', f'normal {k} invalid')
            if s0[k] != s0[(k + 4) % 8] or s0[k] <= 0 or s0[k] > s1[k]:
                return CheckResult(False, 'REJECTED', f's0 monotonicity/symmetry violated at {k}')
        if max(b - a for a, b in zip(s0, s1)) != _q(sf['hausdorff_support_lipschitz']):
            return CheckResult(False, 'REJECTED', 'hausdorff_support_lipschitz mismatch')

        v0, a0 = _polygon_from_supports(normals, s0)
        _, a_half = _polygon_from_supports(normals, _support_at_depth(s0, s1, F(1, 2)))
        v1_exp = [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)]
        if (
            a0 != _q(sf['area_h0'])
            or a_half != _q(sf['area_h_half'])
            or area_ru != _q(sf['area_h1_R_univ'])
            or not (a0 < a_half < area_ru)
        ):
            return CheckResult(False, 'REJECTED', 'section family areas invalid')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h0']] != v0:
            return CheckResult(False, 'REJECTED', 'vertices_h0 mismatch')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h1_R_univ']] != v1_exp:
            return CheckResult(False, 'REJECTED', 'vertices_h1_R_univ mismatch')

        # 6. Route A — Unconditional ALL-SE(2) Finite Forcing Capacity Ladder & R02.2 Contradictions
        ra = cert['route_a_global_exclusion']
        ladder = ra['forcing_ladder']
        if not isinstance(ladder, list) or len(ladder) < 2:
            return CheckResult(False, 'REJECTED', 'forcing_ladder too short')
        max_beta = F(0)
        best_fam = None
        for entry in ladder:
            fids = entry['family_ids']
            beta_c = _q(entry['certified_beta_lb'])
            if entry['method'] == 'SINGLE_CURVE_CONVEX_HULL_AREA':
                if len(fids) != 1 or fids[0] not in curve_map:
                    return CheckResult(False, 'REJECTED', 'invalid single-curve ladder entry')
                if _hull_area(curve_map[fids[0]]['verts']) != beta_c:
                    return CheckResult(False, 'REJECTED', 'single-curve hull area mismatch')
            elif entry['method'] == 'ALL_SE2_CHORD_TIMES_HALF_MIN_WIDTH':
                if len(fids) != 2 or fids[0] != 'UnitSeg' or fids[1] not in curve_map:
                    return CheckResult(False, 'REJECTED', f'invalid 2-curve ladder entry {fids}')
                if curve_map['UnitSeg']['ep_sq'] != F(1):
                    return CheckResult(False, 'REJECTED', 'UnitSeg endpoint distance squared != 1')
                cid = fids[1]
                w_cert = _q(entry['certified_w_min_lb'])
                if beta_c != w_cert / F(2):
                    return CheckResult(False, 'REJECTED', f'beta != w_min/2 for {cid}')
                wit = entry['min_width_witness']
                if wit['curve_id'] != cid:
                    return CheckResult(False, 'REJECTED', f'min_width_witness curve_id mismatch for {cid}')
                h_exp = _hull(curve_map[cid]['verts'])
                if [(_q(p[0]), _q(p[1])) for p in wit['hull_vertices']] != h_exp:
                    return CheckResult(False, 'REJECTED', f'hull_vertices mismatch for {cid}')
                if _hull_area(h_exp) != _q(wit['hull_area']):
                    return CheckResult(False, 'REJECTED', f'hull_area mismatch for {cid}')
                m = len(h_exp)
                ew_list = wit['edge_widths']
                if len(ew_list) != m:
                    return CheckResult(False, 'REJECTED', f'edge_widths count mismatch for {cid}')
                min_w_sq_exp = None
                bind_idx = -1
                for j, ew in enumerate(ew_list):
                    if ew['edge_idx'] != j:
                        return CheckResult(False, 'REJECTED', f'edge_idx mismatch at {j} for {cid}')
                    p0, p1 = h_exp[j], h_exp[(j + 1) % m]
                    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                    len_sq = dx * dx + dy * dy
                    max_cross = max(abs((q[0] - p0[0]) * dy - (q[1] - p0[1]) * dx) for q in h_exp)
                    w_sq = (max_cross * max_cross) / len_sq
                    if _q(ew['edge_len_sq']) != len_sq or _q(ew['max_cross_abs']) != max_cross or _q(ew['width_sq']) != w_sq:
                        return CheckResult(False, 'REJECTED', f'edge width calculation mismatch at {j} for {cid}')
                    if min_w_sq_exp is None or w_sq < min_w_sq_exp:
                        min_w_sq_exp = w_sq
                        bind_idx = j
                if min_w_sq_exp != _q(wit['min_width_sq']) or bind_idx != wit['binding_edge_idx']:
                    return CheckResult(False, 'REJECTED', f'min_width_sq or binding_edge_idx mismatch for {cid}')
                if entry['strict_inequality']:
                    if not (min_w_sq_exp > w_cert * w_cert):
                        return CheckResult(False, 'REJECTED', f'strict width bound failed for {cid}')
                else:
                    if not (min_w_sq_exp >= w_cert * w_cert):
                        return CheckResult(False, 'REJECTED', f'width bound failed for {cid}')
            else:
                return CheckResult(False, 'REJECTED', f"unknown ladder method {entry['method']}")
            if beta_c > max_beta:
                max_beta = beta_c
                best_fam = fids

        sharpest_beta = _q(ra['sharpest_unconditional_beta_lb'])
        if sharpest_beta != max_beta or ra['sharpest_forcing_family'] != best_fam:
            return CheckResult(False, 'REJECTED', 'sharpest_unconditional_beta_lb mismatch')

        contras = ra['contradiction_certificates_r02_2']
        if not isinstance(contras, list) or len(contras) < 3:
            return CheckResult(False, 'REJECTED', 'missing Theorem R02.2 contradiction certificates')
        seen_comp: set[str] = set()
        for cc in contras:
            cid_c = cc['competitor_id']
            seen_comp.add(cid_c)
            a_ub = _q(cc['competitor_area_ub'])
            b_lb = _q(cc['forcing_beta_lb'])
            gap = _q(cc['area_gap'])
            if b_lb != sharpest_beta or cc['forcing_family'] != best_fam:
                return CheckResult(False, 'REJECTED', f'contradiction {cid_c} forcing bound mismatch')
            if cid_c == 'K_0_bottom_section' and a_ub != a0:
                return CheckResult(False, 'REJECTED', 'K_0 contradiction area_ub != area_h0')
            if cid_c == 'disk_radius_1_4':
                pi_ub = _q(cc['pi_upper_bound_used'])
                if pi_ub < F(22, 7) or a_ub != pi_ub / F(16):
                    return CheckResult(False, 'REJECTED', 'disk_radius_1_4 contradiction unsafe pi bound')
            if cid_c == 'conv_anchor_T' and a_ub != F(1, 8):
                return CheckResult(False, 'REJECTED', 'conv_anchor_T contradiction area != 1/8')
            if not (a_ub < b_lb) or gap != b_lb - a_ub or cc.get('excluded_unconditionally') is not True:
                return CheckResult(False, 'REJECTED', f'contradiction {cid_c} inequality failed')
        if not {'K_0_bottom_section', 'disk_radius_1_4', 'conv_anchor_T'}.issubset(seen_comp):
            return CheckResult(False, 'REJECTED', 'missing required competitor contradiction certificates')

        # 7. Route B — Global Area-Escape-Length Inequality
        rb = cert['route_b_escape_length_duality']
        if _q(rb['global_constant_c_lb']) != sharpest_beta or _q(rb['scale_invariant_ratio_lb']) != sharpest_beta:
            return CheckResult(False, 'REJECTED', 'Route B global constant mismatch')
        for bsm in rb['escape_length_bounds_samples']:
            ba = _q(bsm['area'])
            esq = _q(bsm['escape_length_sq_strict_ub'])
            if esq != ba / sharpest_beta or bsm['cannot_be_universal_from_route_b'] != (esq <= F(1)):
                return CheckResult(False, 'REJECTED', f"Route B sample invalid for {bsm['body_id']}")

        # 8. Unconditional two-sided sandwich on alpha_c
        sw = cert['alpha_c_unconditional_sandwich']
        if (
            _q(sw['lower_bound_strict']) != sharpest_beta
            or _q(sw['upper_bound_universal_R_univ']) != area_ru
            or _q(sw['sandwich_width']) != area_ru - sharpest_beta
            or not (sharpest_beta < area_ru)
        ):
            return CheckResult(False, 'REJECTED', 'alpha_c unconditional sandwich invalid')

        # 9. Unconditional interior depth bound h_* > h_lb_strict
        udb = cert['unconditional_interior_depth_bound']
        if udb['witness_curve_id'] != 'Broadworm4' or udb['binding_facet_idx'] != 2:
            return CheckResult(False, 'REJECTED', 'unconditional_interior_depth_bound witness mismatch')
        if _q(udb['certified_half_width_strict_lb']) != sharpest_beta:
            return CheckResult(False, 'REJECTED', 'unconditional_interior_depth_bound half-width mismatch')
        h_lb_exp = (sharpest_beta - s0[2]) / (s1[2] - s0[2])
        if not (F(0) < h_lb_exp < F(1)) or _q(udb['h_lb_strict']) != h_lb_exp:
            return CheckResult(False, 'REJECTED', 'h_lb_strict mismatch')
        _, area_hlb_exp = _polygon_from_supports(normals, _support_at_depth(s0, s1, h_lb_exp))
        if _q(udb['area_at_h_lb']) != area_hlb_exp:
            return CheckResult(False, 'REJECTED', 'area_at_h_lb mismatch')

        # 10. Simultaneous 12-curve critical section certificate at h_cert(Gamma_12)
        crit = cert['critical_section_12_curve_suite']
        h_cert = _q(crit['h_cert_gamma'])
        if not (h_lb_exp < h_cert < F(1)):
            return CheckResult(False, 'REJECTED', 'h_cert_gamma violates h_lb_strict < h_cert < 1')
        if _q(crit['depth_gap_above_unconditional_lb']) != h_cert - h_lb_exp:
            return CheckResult(False, 'REJECTED', 'depth_gap_above_unconditional_lb mismatch')
        s_crit_exp = _support_at_depth(s0, s1, h_cert)
        if [_q(x) for x in crit['supports_at_h_cert']] != s_crit_exp:
            return CheckResult(False, 'REJECTED', 'supports_at_h_cert mismatch')
        v_crit_exp, a_crit_exp = _polygon_from_supports(normals, s_crit_exp)
        if [(_q(p[0]), _q(p[1])) for p in crit['vertices_at_h_cert']] != v_crit_exp:
            return CheckResult(False, 'REJECTED', 'vertices_at_h_cert mismatch')
        if _q(crit['area_at_h_cert']) != a_crit_exp or _q(crit['area_ratio_vs_R_univ']) != a_crit_exp / area_ru:
            return CheckResult(False, 'REJECTED', 'area_at_h_cert or ratio mismatch')

        placements = crit['placements']
        if len(placements) != len(curve_map):
            return CheckResult(False, 'REJECTED', '12-curve placement count mismatch')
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
            h_ci = _q(pl['h_certified'])
            if not (F(0) <= h_ci <= h_cert):
                return CheckResult(False, 'REJECTED', f'h_certified out of range for {cid}')
            s_ci = _support_at_depth(s0, s1, h_ci)
            claimed_sups = [_q(x) for x in pl['facet_supports']]
            if len(claimed_sups) != 8:
                return CheckResult(False, 'REJECTED', f'facet_supports length != 8 for {cid}')
            for k in range(8):
                sup_k = max(_dot(normals[k], v) for v in exp_pverts)
                if sup_k != claimed_sups[k] or sup_k > s_ci[k] or sup_k > s_crit_exp[k]:
                    return CheckResult(False, 'REJECTED', f'halfplane containment violated for {cid} at facet {k}')
            if h_ci > max_h_seen:
                max_h_seen = h_ci
        if max_h_seen != h_cert:
            return CheckResult(False, 'REJECTED', 'h_cert_gamma != max(h_certified)')
        binding_exp = [pl['curve_id'] for pl in placements if _q(pl['h_certified']) == h_cert]
        if crit['binding_curves'] != binding_exp:
            return CheckResult(False, 'REJECTED', 'binding_curves mismatch')

        # 11. KT-R01 overlap bridge at the EXACT certified placements inside K_{h_cert(Gamma_12)}
        bridge = cert['kt_r01_overlap_bridge']
        delta = _q(bridge['delta'])
        h_sc = _q(bridge['half_side'])
        if delta <= 0 or h_sc <= 0 or F(2) * h_sc * h_sc > delta * delta:
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge violates 2*h^2 <= delta^2')
        if len(bridge['placements']) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge placement count mismatch')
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
            'VERIFIED_EXACT_RATIONAL_ADS_R03',
            (
                f'verified R02 baseline, unconditional ALL-SE(2) sandwich '
                f'{ra["sharpest_unconditional_beta_lb"]} < alpha_c <= {ru["r_univ_area_exact"]} < pi/4, '
                f'Route B A(K) > ({ra["sharpest_unconditional_beta_lb"]})*E(K)^2, '
                f'h_lb={udb["h_lb_strict"]} < h_cert={crit["h_cert_gamma"]} < 1, '
                f'all {len(curve_map)} SE(2)-distinct curves inside K_{{h_cert}}, and KT-R01 bridge'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
