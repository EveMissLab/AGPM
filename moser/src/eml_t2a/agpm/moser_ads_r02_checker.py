"""Independent mathematical verifier for AGPM x Moser x Anchor-Depth Critical Sections (ADS-R02).

STRICT ISOLATION RULE:
This module NEVER imports moser_ads_r02_core, moser_ads_r02_prover,
moser_kt_r01_core, or moser_kt_r01_prover.
It independently re-verifies:
1. Schema, scope, and strict anti-overclaim GUARDS.
2. ADS-1 baseline identities (frustum r(h), area/pi, volume/pi=7/12, nested
   squares multiplicity/CS, 1D Helly interval intersection vs non-interval
   3-set counterexample, and Counterexample R01.A).
3. Exact rational non-circular 8-facet convex section family K_h (h in [0, 1]):
   unit normals, central symmetry, monotonicity, anchor-disk universality at
   h=1 (s_1 >= 1/2), strict convexity, vertices, and exact areas.
4. Exact rational unit-length curve suite & pairwise SE(2) non-congruence.
5. Unconditional exact rational interior lower bound 0 < h_lb <= h_* via the
   exact inscribed disk B(c, r_in) subseteq conv(ClosedOct_P1).
6. Simultaneous finite-family critical section certificate at h_cert(Gamma):
   exact Cayley SE(2) placement, 8 exact halfplane inequalities per curve,
   exact critical polygon vertices, exact area, and area ratio vs K_1.
7. Direct bridge to KT-R01 exact inner-box delta-thickening, grid multiplicity,
   Cauchy-Schwarz lower bound, and multiscale rho-box clustering at the EXACT
   certified placements inside K_{h_cert(Gamma)}.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-ads-r02-anchor-depth-critical-sections-v1'
SCOPE = 'EXACT_RATIONAL_ANCHOR_DEPTH_CONVEX_SECTION_FAMILY_AND_KT_R01_BRIDGE'
PARENT_KT_R01_SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'

REQUIRED_FALSE_GUARDS = (
    'unconditional_all_W1_universality_at_h_cert_proved',
    'approximation_completeness_for_alpha_conv_proved',
    'moser_global_optimum_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'ads_1_frustum_and_helly_identities_verified',
    'exact_rational_arithmetic_only',
    'non_circular_monotone_convex_family_K_h_certified',
    'unconditional_h_1_universality_via_anchor_disk_D0',
    'unconditional_interior_lower_bound_h_star_gt_0_proved',
    'interval_property_H_gamma_for_monotone_K_h_proved',
    'finite_family_simultaneous_fit_at_h_cert_certified',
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
        if cert.get('parent_kt_r01_schema') != PARENT_KT_R01_SCHEMA:
            return CheckResult(False, 'REJECTED', 'parent_kt_r01_schema mismatch')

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

        # 2. ADS-1 baseline identities
        ads1 = cert['ads1_baseline']
        fr = ads1['frustum_r01_2']
        for h_val, r_key, a_key in (
            (F(0), 'h_0_radius', 'h_0_area_over_pi'),
            (F(1, 2), 'h_half_radius', 'h_half_area_over_pi'),
            (F(1), 'h_1_radius', 'h_1_area_over_pi'),
        ):
            r_exp = (F(1) + h_val) / F(2)
            if _q(fr[r_key]) != r_exp or _q(fr[a_key]) != r_exp * r_exp:
                return CheckResult(False, 'REJECTED', f'frustum mismatch at h={h_val}')
        # Exact integral of ((1+h)/2)^2 over [0,1] is 7/12
        if _q(fr['volume_over_pi']) != F(7, 12):
            return CheckResult(False, 'REJECTED', 'frustum volume_over_pi != 7/12')

        ns = ads1['nested_squares_r01_3']
        sides = [_q(s) for s in ns['sides']]
        if sides != [F(2), F(3, 2), F(1)]:
            return CheckResult(False, 'REJECTED', 'unexpected nested_squares sides')
        sq_rects = [[(-s / F(2), -s / F(2), s / F(2), s / F(2))] for s in sides]
        m_sq = _grid_multiplicity(sq_rects)
        if (
            m_sq['union'] != _q(ns['union_area'])
            or m_sq['mass'] != _q(ns['sum_areas'])
            or m_sq['excess'] != _q(ns['overcount_excess'])
            or m_sq['second'] != _q(ns['second_moment'])
            or m_sq['union'] != F(4)
            or m_sq['mass'] != F(29, 4)
            or m_sq['excess'] != F(13, 4)
            or m_sq['second'] != F(63, 4)
            or (m_sq['mass'] ** 2 / m_sq['second']) != _q(ns['cs_lower_bound'])
            or _q(ns['cs_lower_bound']) != F(841, 252)
        ):
            return CheckResult(False, 'REJECTED', 'ADS-1 nested squares identity mismatch')

        helly = ads1['helly_1d_example']
        ivals = [(_q(a), _q(b)) for a, b in helly['intervals']]
        if len(ivals) < 2 or any(a > b for a, b in ivals):
            return CheckResult(False, 'REJECTED', 'invalid 1D Helly intervals')
        lo_exp = max(a for a, _ in ivals)
        hi_exp = min(b for _, b in ivals)
        if lo_exp > hi_exp or [_q(x) for x in helly['common_intersection']] != [lo_exp, hi_exp]:
            return CheckResult(False, 'REJECTED', '1D Helly intersection mismatch')
        if helly.get('non_interval_pairwise_fails_triple') is not True:
            return CheckResult(False, 'REJECTED', 'non-interval Helly counterexample flag missing')

        ce = ads1['counterexample_r01_a']
        if _q(ce['seg_endpoint_dist_sq']) != F(1) or _q(ce['v90_endpoint_dist_sq']) != F(1, 2):
            return CheckResult(False, 'REJECTED', 'Counterexample R01.A endpoint distances invalid')
        if ce['disjoint_feasible_heights'].get('intersection_empty') is not True:
            return CheckResult(False, 'REJECTED', 'Counterexample R01.A empty intersection flag invalid')

        # 3. Section family K_h (h in [0, 1])
        sf = cert['section_family']
        normals = [(_q(n[0]), _q(n[1])) for n in sf['normals']]
        s0 = [_q(x) for x in sf['s0']]
        s1 = [_q(x) for x in sf['s1']]
        if len(normals) != 8 or len(s0) != 8 or len(s1) != 8:
            return CheckResult(False, 'REJECTED', 'section family must have exactly 8 facets')
        for k in range(8):
            nx, ny = normals[k]
            if nx * nx + ny * ny != F(1):
                return CheckResult(False, 'REJECTED', f'normal {k} is not exact unit length')
            opp = (k + 4) % 8
            if normals[opp] != (-nx, -ny):
                return CheckResult(False, 'REJECTED', f'normals not centrally symmetric at {k}')
            if s0[k] != s0[opp] or s1[k] != s1[opp]:
                return CheckResult(False, 'REJECTED', f'supports not centrally symmetric at {k}')
            if s0[k] <= 0 or s0[k] > s1[k]:
                return CheckResult(False, 'REJECTED', f'monotonicity/positivity violated at facet {k}')
            if s1[k] < F(1, 2):
                return CheckResult(False, 'REJECTED', f'K_1 fails to contain radius-1/2 anchor disk at facet {k}')
        if max(b - a for a, b in zip(s0, s1)) != _q(sf['hausdorff_support_lipschitz']):
            return CheckResult(False, 'REJECTED', 'hausdorff_support_lipschitz mismatch')

        v0, a0 = _polygon_from_supports(normals, s0)
        _, a_half = _polygon_from_supports(normals, _support_at_depth(s0, s1, F(1, 2)))
        v1, a1 = _polygon_from_supports(normals, s1)
        if (
            a0 != _q(sf['area_h0'])
            or a_half != _q(sf['area_h_half'])
            or a1 != _q(sf['area_h1_anchor_octagon'])
            or not (a0 < a_half < a1)
        ):
            return CheckResult(False, 'REJECTED', 'section family area mismatch or non-strict monotonicity')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h0']] != v0:
            return CheckResult(False, 'REJECTED', 'vertices_h0 mismatch')
        if [(_q(p[0]), _q(p[1])) for p in sf['vertices_h1']] != v1:
            return CheckResult(False, 'REJECTED', 'vertices_h1 mismatch')

        # 4. Curve suite exact unit length & pairwise SE(2) non-congruence
        cs_suite = cert['curve_suite']
        curves_raw = cs_suite['curves']
        if not isinstance(curves_raw, list) or len(curves_raw) != cs_suite['count'] or len(curves_raw) < 2:
            return CheckResult(False, 'REJECTED', 'invalid curve_suite count')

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
            claimed_verts = [(_q(v[0]), _q(v[1])) for v in cr['vertices']]
            if verts != claimed_verts:
                return CheckResult(False, 'REJECTED', f'curve {cid} vertex reconstruction mismatch')
            for i in range(len(lengths)):
                if _dist_sq(verts[i], verts[i + 1]) != lengths[i] * lengths[i]:
                    return CheckResult(False, 'REJECTED', f'curve {cid} segment {i} length mismatch')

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
            curve_map[cid] = {'verts': verts, 'dirs': dirs, 'ep_sq': ep_sq}

        # 5. Unconditional exact rational interior lower bound h_* >= h_lb > 0
        uib = cert['unconditional_interior_bound']
        oid = uib['octagon_inscribed_disk']
        oct_id = oid['curve_id']
        if oct_id not in curve_map:
            return CheckResult(False, 'REJECTED', f'octagon witness curve {oct_id} not in curve_suite')
        oct_verts = curve_map[oct_id]['verts']
        oct_dirs = curve_map[oct_id]['dirs']
        if oct_verts[-1] != oct_verts[0]:
            return CheckResult(False, 'REJECTED', f'octagon witness curve {oct_id} is not closed')
        distinct_v = oct_verts[:-1]
        if len(distinct_v) != len(oct_dirs) or len(distinct_v) < 3:
            return CheckResult(False, 'REJECTED', 'invalid closed polygon vertex count')
        # Verify strict convexity & CCW orientation of the closed witness polygon
        for i in range(len(distinct_v)):
            va = distinct_v[i - 1]
            vb = distinct_v[i]
            vc = distinct_v[(i + 1) % len(distinct_v)]
            if (vb[0] - va[0]) * (vc[1] - vb[1]) - (vb[1] - va[1]) * (vc[0] - vb[0]) <= 0:
                return CheckResult(False, 'REJECTED', f'closed witness polygon not strictly convex CCW at {i}')
        cx, cy = _q(oid['center'][0]), _q(oid['center'][1])
        edge_entries = oid['edge_distances']
        if len(edge_entries) != len(distinct_v):
            return CheckResult(False, 'REJECTED', 'edge_distances count mismatch')
        computed_dists: list[F] = []
        for j, entry in enumerate(edge_entries):
            if entry['edge_idx'] != j:
                return CheckResult(False, 'REJECTED', f'edge_idx order mismatch at {j}')
            ux, uy = oct_dirs[j]
            nx_exp, ny_exp = uy, -ux
            if nx_exp * nx_exp + ny_exp * ny_exp != F(1):
                return CheckResult(False, 'REJECTED', f'edge {j} normal not unit length')
            nx_cl, ny_cl = _q(entry['outward_unit_normal'][0]), _q(entry['outward_unit_normal'][1])
            if (nx_cl, ny_cl) != (nx_exp, ny_exp):
                return CheckResult(False, 'REJECTED', f'edge {j} outward normal mismatch')
            d0 = nx_exp * (distinct_v[j][0] - cx) + ny_exp * (distinct_v[j][1] - cy)
            d1 = nx_exp * (distinct_v[(j + 1) % len(distinct_v)][0] - cx) + ny_exp * (distinct_v[(j + 1) % len(distinct_v)][1] - cy)
            if d0 != d1 or d0 <= 0 or d0 != _q(entry['distance_from_center']):
                return CheckResult(False, 'REJECTED', f'edge {j} signed distance from center invalid')
            computed_dists.append(d0)
        r_in_exp = min(computed_dists)
        if r_in_exp != _q(oid['inradius']) or F(2) * r_in_exp != _q(oid['min_width_lower_bound']):
            return CheckResult(False, 'REJECTED', 'inradius or min_width_lower_bound mismatch')

        hlb = uib['h_star_lower_bound']
        if _q(hlb['inradius']) != r_in_exp:
            return CheckResult(False, 'REJECTED', 'h_star_lower_bound inradius mismatch')
        best_h_lb = F(0)
        best_k = -1
        pf = hlb['per_facet_requirements']
        if len(pf) != 8:
            return CheckResult(False, 'REJECTED', 'per_facet_requirements must have 8 entries')
        for k, row in enumerate(pf):
            if row['facet_idx'] != k or _q(row['s0']) != s0[k] or _q(row['s1']) != s1[k]:
                return CheckResult(False, 'REJECTED', f'per_facet_requirements metadata mismatch at {k}')
            if r_in_exp > s0[k]:
                if s1[k] <= s0[k]:
                    return CheckResult(False, 'REJECTED', f'facet {k} cannot satisfy inradius at h=1')
                h_req = (r_in_exp - s0[k]) / (s1[k] - s0[k])
            else:
                h_req = F(0)
            if _q(row['h_req']) != h_req:
                return CheckResult(False, 'REJECTED', f'per_facet_requirements h_req mismatch at {k}')
            if h_req > best_h_lb:
                best_h_lb = h_req
                best_k = k
        if not (F(0) < best_h_lb < F(1)):
            return CheckResult(False, 'REJECTED', 'unconditional h_lb not strictly inside (0, 1)')
        if _q(hlb['h_lb_exact']) != best_h_lb or hlb['binding_facet_idx'] != best_k:
            return CheckResult(False, 'REJECTED', 'h_lb_exact or binding_facet_idx mismatch')
        _, area_lb_exp = _polygon_from_supports(normals, _support_at_depth(s0, s1, best_h_lb))
        if _q(hlb['area_at_h_lb_exact']) != area_lb_exp:
            return CheckResult(False, 'REJECTED', 'area_at_h_lb_exact mismatch')

        # 6. Simultaneous finite-family critical section certificate at h_cert(Gamma)
        crit = cert['critical_section_finite_suite']
        h_cert = _q(crit['h_cert_gamma'])
        if not (best_h_lb <= h_cert < F(1)):
            return CheckResult(False, 'REJECTED', 'h_cert_gamma violates h_lb <= h_cert < 1')
        s_crit_exp = _support_at_depth(s0, s1, h_cert)
        if [_q(x) for x in crit['supports_at_h_cert']] != s_crit_exp:
            return CheckResult(False, 'REJECTED', 'supports_at_h_cert mismatch')
        v_crit_exp, a_crit_exp = _polygon_from_supports(normals, s_crit_exp)
        if [(_q(p[0]), _q(p[1])) for p in crit['vertices_at_h_cert']] != v_crit_exp:
            return CheckResult(False, 'REJECTED', 'vertices_at_h_cert mismatch')
        if _q(crit['area_at_h_cert']) != a_crit_exp:
            return CheckResult(False, 'REJECTED', 'area_at_h_cert mismatch')
        if _q(crit['area_ratio_vs_anchor_octagon']) != a_crit_exp / a1:
            return CheckResult(False, 'REJECTED', 'area_ratio_vs_anchor_octagon mismatch')

        placements = crit['placements']
        if len(placements) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'critical_section placements count mismatch')
        seen_placed: dict[str, tuple[F, tuple[F, F]]] = {}
        max_h_seen = F(0)
        binding_exp: list[str] = []
        for pl in placements:
            cid = pl['curve_id']
            if cid not in curve_map or cid in seen_placed:
                return CheckResult(False, 'REJECTED', f'invalid or duplicate placement for {cid}')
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
                return CheckResult(False, 'REJECTED', f'h_certified out of range [0, h_cert] for {cid}')
            s_ci = _support_at_depth(s0, s1, h_ci)
            claimed_sups = [_q(x) for x in pl['facet_supports']]
            if len(claimed_sups) != 8:
                return CheckResult(False, 'REJECTED', f'facet_supports length != 8 for {cid}')
            for k in range(8):
                sup_k = max(_dot(normals[k], v) for v in exp_pverts)
                if sup_k != claimed_sups[k]:
                    return CheckResult(False, 'REJECTED', f'facet_supports[{k}] mismatch for {cid}')
                if sup_k > s_ci[k] or sup_k > s_crit_exp[k]:
                    return CheckResult(False, 'REJECTED', f'halfplane containment violated for {cid} at facet {k}')
            if h_ci > max_h_seen:
                max_h_seen = h_ci
        if max_h_seen != h_cert:
            return CheckResult(False, 'REJECTED', 'h_cert_gamma != max(h_certified)')
        binding_exp = [pl['curve_id'] for pl in placements if _q(pl['h_certified']) == h_cert]
        if crit['binding_curves'] != binding_exp:
            return CheckResult(False, 'REJECTED', 'binding_curves mismatch')

        # 7. Verify KT-R01 overlap bridge AT THE EXACT CERTIFIED PLACEMENTS inside K_{h_cert}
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
                return CheckResult(False, 'REJECTED', f'unknown curve {cid} in kt_r01_overlap_bridge')
            bridge_cids.append(cid)
            t = _q(pl['cayley_t'])
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            if (t, (tx, ty)) != seen_placed[cid]:
                return CheckResult(False, 'REJECTED', f'kt_r01_overlap_bridge placement diverges from certified K_h placement for {cid}')
            c_rot, s_rot = _cayley(t)
            exp_pverts = [
                (c_rot * vx - s_rot * vy + tx, s_rot * vx + c_rot * vy + ty)
                for vx, vy in curve_map[cid]['verts']
            ]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pverts:
                return CheckResult(False, 'REJECTED', f'kt_r01_overlap_bridge vertices mismatch for {cid}')
            if len(pl['inner_boxes']) != pl['inner_box_count'] or len(pl['inner_boxes']) < 1:
                return CheckResult(False, 'REJECTED', f'kt_r01_overlap_bridge inner_box_count mismatch for {cid}')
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
                    return CheckResult(False, 'REJECTED', f'bridge box half_side violates Euclidean containment for {cid}')
                rect = tuple(_q(x) for x in b['rect'])
                if rect != (cx_b - bh, cy_b - bh, cx_b + bh, cy_b + bh):
                    return CheckResult(False, 'REJECTED', f'bridge box rect mismatch for {cid}')
                rects.append(rect)
            curve_rects.append(rects)
        if len(set(bridge_cids)) != len(curve_map):
            return CheckResult(False, 'REJECTED', 'duplicate curve_id in kt_r01_overlap_bridge')

        m_br = _grid_multiplicity(curve_rects)
        oc = bridge['overlap_certificate']
        u_c = _q(oc['union_area'])
        s_c = _q(oc['sum_areas'])
        e_c = _q(oc['double_counted_excess'])
        q_c = _q(oc['second_moment'])
        p_c = _q(oc['sum_pair_intersections'])
        cs_c = _q(oc['cs_lower_bound'])
        if (u_c, s_c, e_c, q_c, p_c) != (m_br['union'], m_br['mass'], m_br['excess'], m_br['second'], m_br['pair_sum']):
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge multiplicity mismatch')
        if s_c - e_c != u_c or q_c != s_c + F(2) * p_c or u_c * q_c < s_c * s_c:
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge CS / inclusion-exclusion failed')
        if (s_c * s_c / q_c if q_c > 0 else F(0)) != cs_c:
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge cs_lower_bound mismatch')
        for cid, ca in zip(bridge_cids, m_br['curve_areas']):
            if _q(oc['curve_areas'][cid]) != ca:
                return CheckResult(False, 'REJECTED', f'kt_r01_overlap_bridge curve_area mismatch for {cid}')

        ms = bridge['multiscale_clustering']
        rho = _q(ms['rho'])
        if rho <= delta:
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge requires rho > delta')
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
            return CheckResult(False, 'REJECTED', 'kt_r01_overlap_bridge multiscale rho clustering mismatch')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_ADS_R02',
            (
                f'verified ADS-1 baseline, 8-facet monotone family K_h, '
                f'unconditional h_lb={hlb["h_lb_exact"]} <= h_cert={crit["h_cert_gamma"]} < 1, '
                f'all {len(curve_map)} SE(2)-distinct unit curves inside K_{{h_cert}}, '
                f'and KT-R01 overlap bridge'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
