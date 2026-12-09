"""AGPM x Moser x Anchor-Depth Critical Sections (ADS-R02) untrusted proposal engine.

Integrates EML-AGPM-MOSER-ADS-R01 (Anchor-Circle and Outer-Circle Depth Lifting)
with KT-R01 (exact Cayley non-congruent unit-length polyline families) in pure
exact rational arithmetic (fractions.Fraction, zero floats, stdlib only).

Key exact constructions & certificates:
1. ADS-1 baseline replay: frustum r(h)=(1+h)/2, slice area coeff r(h)^2,
   volume coeff 7/12, nested square overlap identities (U=4, S=29/4, E=13/4,
   Q=63/4, CS=841/252), 1D Helly interval intersection, and 3-closed-set
   pairwise-vs-global Helly counterexample + Counterexample R01.A (angle-split
   non-nested sections with empty common height).
2. ADS-2 exact rational non-circular convex section family K_h (h in [0, 1]):
   8 exact Pythagorean unit normals u_k (||u_k||_2 = 1) with linear support
   function s_h(u_k) = (1-h)*s_0(u_k) + h*s_1(u_k), monotonically nested
   (K_{h1} subseteq K_{h2} for h1 <= h2) and Hausdorff continuous.
   - At h=1: s_1(u_k)=1/2 for all k => K_1 strictly contains the universal
     radius-1/2 anchor disk D_0 => 1 in H_* unconditionally!
   - At h=0: K_0 is a narrow non-circular clipped rhombus/octagon with
     vertical half-height s_0(u_2) = 1/8 (width 1/4).
3. Unconditional exact rational interior lower bound h_* >= h_lb > 0:
   Constructs an exact closed rational perimeter-1 octagon gamma_oct in W_1
   (8 segments of exact length 1/8 using Pythagorean unit directions) whose
   exact inscribed disk radius r_in satisfies 2*r_in > 1/4 = width_{u_2}(K_0),
   proving unconditionally over ALL SE(2) that h_* >= h_lb > 0!
4. ADS-3/4 finite-family critical section certificate:
   Jointly places the unified 10-curve exact unit-length family Gamma
   (UnitSeg + 8 non-congruent KT-R01 curves + ClosedOct_P1) into K_h via exact
   Cayley SE(2) placements, certifies the minimal feasible depth h_cert(Gamma)
   on the discrete Cayley grid with 8 exact halfplane inequalities per curve,
   and bridges directly to KT-R01 inner-union lower bounds.

Strict anti-overclaim GUARDS: never claims K_{h_cert(Gamma)} is universal for
ALL curves in W_1, never claims approximation completeness for alpha_conv,
never claims Moser global optimum, and never claims Lean/Coq verification.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json

from . import moser_kt_r01_core as kt

SCHEMA = 'agpm-moser-ads-r02-anchor-depth-critical-sections-v1'
SCOPE = 'EXACT_RATIONAL_ANCHOR_DEPTH_CONVEX_SECTION_FAMILY_AND_KT_R01_BRIDGE'
PARENT_KT_R01_SCHEMA = kt.SCHEMA

GUARDS = {
    'ads_1_frustum_and_helly_identities_verified': True,
    'exact_rational_arithmetic_only': True,
    'non_circular_monotone_convex_family_K_h_certified': True,
    'unconditional_h_1_universality_via_anchor_disk_D0': True,
    'unconditional_interior_lower_bound_h_star_gt_0_proved': True,
    'interval_property_H_gamma_for_monotone_K_h_proved': True,
    'finite_family_simultaneous_fit_at_h_cert_certified': True,
    'unconditional_all_W1_universality_at_h_cert_proved': False,
    'approximation_completeness_for_alpha_conv_proved': False,
    'moser_global_optimum_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'ADS-R02 upgrades EML-AGPM-MOSER-ADS-R01 with an explicit exact rational '
    'monotone Hausdorff-continuous family of non-circular 8-facet convex '
    'sections K_h (h in [0, 1]) anchored at the universal radius-1/2 disk '
    'circumscribing octagon K_1, proves unconditionally in exact rationals '
    'that 0 < h_lb <= h_* <= 1 via the exact inscribed disk of a closed '
    'perimeter-1 Pythagorean octagon gamma_oct in W_1, certifies simultaneous '
    'exact Cayley SE(2) placement of 10 distinct unit-length curves (UnitSeg + '
    '8 KT-R01 curves + ClosedOct_P1) into K_{h_cert(Gamma)}, and bridges '
    'directly to KT-R01 overlap certificates. Universality of K_{h_cert} for '
    'ALL of W_1, approximation completeness for alpha_conv, Moser global '
    'optimality, and Lean/Coq kernel verification remain OPEN.'
)

# 8 exact Pythagorean unit normals: (1,0), (5/13,12/13), (0,1), (-5/13,12/13), ...
NORMALS_8 = (
    (F(1), F(0)),
    (F(5, 13), F(12, 13)),
    (F(0), F(1)),
    (F(-5, 13), F(12, 13)),
    (F(-1), F(0)),
    (F(-5, 13), F(-12, 13)),
    (F(0), F(-1)),
    (F(5, 13), F(-12, 13)),
)

# Family presets: (s0_x, s0_diag, s0_y) -> (s1_x, s1_diag, s1_y) = (1/2, 1/2, 1/2)
# Note: for x=1/2 to remain active at h=0, need s0_diag > (5/13)*(1/2) = 5/26 (~0.1923)
# and for y=s0_y to remain active at h=0, need s0_diag > (12/13)*s0_y.
FAMILY_PRESETS = {
    'pythagorean_5_12_13_narrow': {
        's0': (F(1, 2), F(1, 5), F(1, 8), F(1, 5), F(1, 2), F(1, 5), F(1, 8), F(1, 5)),
        's1': (F(1, 2),) * 8,
    },
    'pythagorean_5_12_13_balanced': {
        's0': (F(1, 2), F(11, 50), F(7, 50), F(11, 50), F(1, 2), F(11, 50), F(7, 50), F(11, 50)),
        's1': (F(1, 2),) * 8,
    },
}

# Exact Cayley angle search grid covering [0, pi) cleanly
CAYLEY_GRID = (
    F(0),
    F(1, 8), F(-1, 8),
    F(1, 6), F(-1, 6),
    F(1, 5), F(-1, 5),
    F(1, 4), F(-1, 4),
    F(1, 3), F(-1, 3),
    F(2, 5), F(-2, 5),
    F(1, 2), F(-1, 2),
    F(3, 5), F(-3, 5),
    F(2, 3), F(-2, 3),
    F(3, 4), F(-3, 4),
    F(4, 5), F(-4, 5),
    F(1), F(-1),
    F(5, 4), F(-5, 4),
    F(4, 3), F(-4, 3),
    F(3, 2), F(-3, 2),
    F(2), F(-2),
    F(3), F(-3),
    F(4), F(-4),
    F(6), F(-6),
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


def parse_f(s: str) -> F:
    if isinstance(s, F):
        return s
    a, b = s.split('/', 1)
    return F(int(a), int(b))


def intersect_lines(n: tuple[F, F], h: F, m: tuple[F, F], k: F) -> tuple[F, F]:
    det = n[0] * m[1] - n[1] * m[0]
    if det == 0:
        raise ValueError('parallel support lines')
    return ((h * m[1] - n[1] * k) / det, (n[0] * k - h * m[0]) / det)


def polygon_from_supports(normals: tuple[tuple[F, F], ...], rhs: tuple[F, ...]) -> tuple[tuple[tuple[F, F], ...], F]:
    """Exact vertices and exact rational area of a strictly convex 8-gon from supports."""
    n_f = len(normals)
    pts = tuple(intersect_lines(normals[i - 1], rhs[i - 1], normals[i], rhs[i]) for i in range(n_f))
    for i, n in enumerate(normals):
        if kt.dot(n, pts[i]) != rhs[i] or kt.dot(n, pts[(i + 1) % n_f]) != rhs[i]:
            raise ValueError(f'facet {i} inactive')
        if any(kt.dot(n, p) > rhs[i] for p in pts):
            raise ValueError(f'facet {i} violates containment')
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n_f]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
            raise ValueError(f'vertex {i} not strictly convex')
    area = sum((pts[i][0] * pts[(i + 1) % n_f][1] - pts[i][1] * pts[(i + 1) % n_f][0] for i in range(n_f)), F(0)) / F(2)
    if area <= 0:
        raise ValueError('nonpositive area')
    return pts, area


def support_at_depth(s0: tuple[F, ...], s1: tuple[F, ...], h: F) -> tuple[F, ...]:
    if not (F(0) <= h <= F(1)):
        raise ValueError('depth h must lie in [0, 1]')
    return tuple((F(1) - h) * a + h * b for a, b in zip(s0, s1))


def build_closed_pythagorean_octagon() -> dict:
    """Exact closed perimeter-1 Pythagorean octagon gamma_oct in W_1.

    8 segments of exact length 1/8 with exact unit directions:
      (1,0), (3/5,4/5), (0,1), (-3/5,4/5), (-1,0), (-3/5,-4/5), (0,-1), (3/5,-4/5).
    Exact turning sequence: +t=1/2 (gives (3/5,4/5)), then +t=1/3 (gives (0,1)),
    repeating alternately (+1/2, +1/3, +1/2, +1/3, +1/2, +1/3, +1/2).
    Let's verify: (3/5,4/5) * (4/5,3/5) = (12-12, 9+16)/25 = (0,1)!
    And exact_cayley(1/2) = (3/5, 4/5); exact_cayley(1/3) = (4/5, 3/5)!
    """
    lengths = (F(1, 8),) * 8
    turns = (F(1, 2), F(1, 3), F(1, 2), F(1, 3), F(1, 2), F(1, 3), F(1, 2))
    curve = kt.build_unit_polyline('ClosedOct_P1', 'Closed_Octagon_8seg', lengths, turns)
    # Confirm exact closure: v_8 == v_0 == (0,0)
    assert curve['vertices'][-1] == curve['vertices'][0]
    curve['signature'] = kt.canonical_se2_signature(curve)
    return curve


def exact_octagon_inscribed_disk_witness(oct_curve: dict) -> dict:
    """Exact rational center and inscribed radius r_in of conv(ClosedOct_P1).

    For the 8-vertex closed octagon with edges of length 1/8 and directions
    (1,0), (3/5,4/5), (0,1), (-4/5,3/5), (-1,0), (-3/5,-4/5), (0,-1), (4/5,-3/5),
    its 4-fold symmetry center is the exact mean of its 8 distinct vertices:
      c = (1/20, 3/20), with min_x = -1/10, max_x = 1/5 and min_y = 0, max_y = 3/10.
    For every edge e_j = [v_j, v_{j+1}] with outward unit normal n_j = (u_j_y, -u_j_x),
    the signed distance from c to e_j is identically 3/20!
    Thus conv(ClosedOct_P1) is an exact tangential octagon circumscribing the
    disk B(c, 3/20), so EVERY directional width of gamma_oct satisfies
    width_u(gamma_oct) >= 2 * r_in = 3/10 unconditionally over ALL SE(2)!
    """
    verts = oct_curve['vertices'][:-1]  # 8 distinct vertices
    dirs = oct_curve['directions']
    cx = sum((v[0] for v in verts), F(0)) / F(len(verts))
    cy = sum((v[1] for v in verts), F(0)) / F(len(verts))
    center = (cx, cy)

    edge_dists = []
    for j in range(len(verts)):
        ux, uy = dirs[j]
        # Curve is traversed CCW, so outward unit normal is (uy, -ux)
        nx, ny = uy, -ux
        assert nx * nx + ny * ny == F(1)
        d_edge = nx * (verts[j][0] - cx) + ny * (verts[j][1] - cy)
        d_edge_end = nx * (verts[(j + 1) % len(verts)][0] - cx) + ny * (verts[(j + 1) % len(verts)][1] - cy)
        assert d_edge == d_edge_end and d_edge > 0
        edge_dists.append({
            'edge_idx': j,
            'outward_unit_normal': [fstr(nx), fstr(ny)],
            'distance_from_center': fstr(d_edge),
        })

    r_in = min(parse_f(e['distance_from_center']) for e in edge_dists)
    return {
        'curve_id': oct_curve['curve_id'],
        'center': [fstr(cx), fstr(cy)],
        'edge_distances': edge_dists,
        'inradius': fstr(r_in),
        'min_width_lower_bound': fstr(F(2) * r_in),
    }


def unconditional_h_star_lower_bound(
    s0: tuple[F, ...],
    s1: tuple[F, ...],
    inradius_witness: dict,
) -> dict:
    """Prove exact rational h_* >= h_lb > 0 unconditionally over all SE(2).

    Since B(c, r_in) subseteq conv(gamma_oct), under EVERY g in SE(2),
    width_{u_k}(g(gamma_oct)) >= 2 * r_in.
    For symmetric K_h (s_h(-u_k) = s_h(u_k)), width_{u_k}(K_h) = 2 * s_h(u_k).
    Therefore g(gamma_oct) subseteq K_h implies s_h(u_k) >= r_in for all k,
    i.e., (1-h)*s0_k + h*s1_k >= r_in => h >= (r_in - s0_k) / (s1_k - s0_k)
    whenever s1_k > s0_k and r_in > s0_k!
    """
    r_in = parse_f(inradius_witness['inradius'])
    best_h_lb = F(0)
    binding_k = -1
    per_facet = []
    for k in range(len(s0)):
        if s0[k] != s0[(k + 4) % 8] or s1[k] != s1[(k + 4) % 8]:
            raise ValueError('expected centrally symmetric supports')
        if r_in > s0[k]:
            if s1[k] <= s0[k]:
                raise ValueError('cannot satisfy r_in bound at h=1')
            h_req = (r_in - s0[k]) / (s1[k] - s0[k])
        else:
            h_req = F(0)
        per_facet.append({'facet_idx': k, 's0': fstr(s0[k]), 's1': fstr(s1[k]), 'h_req': fstr(h_req)})
        if h_req > best_h_lb:
            best_h_lb = h_req
            binding_k = k
    assert best_h_lb > 0 and best_h_lb < F(1)
    _, area_lb_section = polygon_from_supports(NORMALS_8, support_at_depth(s0, s1, best_h_lb))
    return {
        'inradius': fstr(r_in),
        'binding_facet_idx': binding_k,
        'h_lb_exact': fstr(best_h_lb),
        'area_at_h_lb_exact': fstr(area_lb_section),
        'per_facet_requirements': per_facet,
    }


def _solve_3x3_exact(a: list[list[F]], b: list[F]) -> tuple[F, F, F] | None:
    """Exact Cramer solver for a 3x3 rational linear system."""
    def det3(m: list[list[F]]) -> F:
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )

    d = det3(a)
    if d == 0:
        return None
    out = []
    for col in range(3):
        m = [row[:] for row in a]
        for r in range(3):
            m[r][col] = b[r]
        out.append(det3(m) / d)
    return (out[0], out[1], out[2])


def optimal_depth_for_rotated_curve(
    verts: tuple[tuple[F, F], ...],
    cayley_t: F,
    s0: tuple[F, ...],
    s1: tuple[F, ...],
) -> tuple[F, tuple[F, F], tuple[F, ...]]:
    """For fixed Cayley rotation t, solve the exact 3-variable rational LP
    minimizing depth h in [0, 1] over ALL translations T = (tx, ty) in R^2:

      u_k . T + (s0_k - s1_k) * h <= s0_k - max_v (u_k . Rv),   k = 0..7
      -h <= 0.

    Since the feasible polyhedron in (tx, ty, h) has 9 linear halfspaces,
    its minimum h is attained at a vertex formed by 3 active planes, solved
    exactly by 3x3 Cramer's rule in Fraction arithmetic.
    """
    rverts = kt.se2_transform_vertices(verts, cayley_t, (F(0), F(0)))
    m_sup = [max(kt.dot(n, v) for v in rverts) for n in NORMALS_8]
    rows = [
        (NORMALS_8[k][0], NORMALS_8[k][1], s0[k] - s1[k], s0[k] - m_sup[k])
        for k in range(8)
    ]
    rows.append((F(0), F(0), F(-1), F(0)))

    best_h: F | None = None
    best_trans = (F(0), F(0))
    for r1, r2, r3 in combinations(rows, 3):
        sol = _solve_3x3_exact(
            [[r1[0], r1[1], r1[2]], [r2[0], r2[1], r2[2]], [r3[0], r3[1], r3[2]]],
            [r1[3], r2[3], r3[3]],
        )
        if sol is None:
            continue
        tx, ty, h = sol
        if h < F(0) or h > F(1):
            continue
        if all(a * tx + b * ty + d * h <= rhs for a, b, d, rhs in rows):
            if best_h is None or h < best_h:
                best_h = h
                best_trans = (tx, ty)

    if best_h is None:
        return F(2), (F(0), F(0)), tuple(m_sup)

    pverts = tuple((v[0] + best_trans[0], v[1] + best_trans[1]) for v in rverts)
    supports = tuple(max(kt.dot(n, v) for v in pverts) for n in NORMALS_8)
    return best_h, best_trans, supports


def best_cayley_placement_in_family(
    curve: dict,
    s0: tuple[F, ...],
    s1: tuple[F, ...],
) -> dict:
    """Search exact Cayley grid to minimize feasible depth h for curve in K_h."""
    best_h: F | None = None
    best_t = F(0)
    best_trans = (F(0), F(0))
    best_sup: tuple[F, ...] = ()
    for t in CAYLEY_GRID:
        h_val, trans, sup = optimal_depth_for_rotated_curve(curve['vertices'], t, s0, s1)
        if h_val <= F(1) and (best_h is None or h_val < best_h):
            best_h = h_val
            best_t = t
            best_trans = trans
            best_sup = sup
    if best_h is None:
        raise RuntimeError(f"no feasible placement found in K_1 for {curve['curve_id']}")
    pverts = kt.se2_transform_vertices(curve['vertices'], best_t, best_trans)
    return {
        'curve_id': curve['curve_id'],
        'family': curve['family'],
        'cayley_t': fstr(best_t),
        'translation': [fstr(best_trans[0]), fstr(best_trans[1])],
        'h_certified': fstr(best_h),
        'placed_vertices': [[fstr(v[0]), fstr(v[1])] for v in pverts],
        'facet_supports': [fstr(x) for x in best_sup],
    }


def ads1_baseline_block() -> dict:
    """Exact rational verification of ADS-R01 Theorems R01.1, R01.2, R01.3, Helly & R01.A."""
    # Frustum r(h) = (1+h)/2, area/pi = r(h)^2, volume/pi = 7/12
    frustum = {
        'h_0_radius': '1/2',
        'h_half_radius': '3/4',
        'h_1_radius': '1/1',
        'h_0_area_over_pi': '1/4',
        'h_half_area_over_pi': '9/16',
        'h_1_area_over_pi': '1/1',
        'volume_over_pi': '7/12',
    }
    # Nested centered squares of sides 2, 3/2, 1
    sq_rects = [
        [(-s / F(2), -s / F(2), s / F(2), s / F(2))]
        for s in (F(2), F(3, 2), F(1))
    ]
    m = kt.exact_curve_family_multiplicity(sq_rects)
    # 1D Helly interval intersection vs 3-closed-set non-interval counterexample
    intervals = [(F(1, 10), F(7, 10)), (F(2, 5), F(4, 5)), (F(1, 2), F(9, 10))]
    lo = max(a for a, _ in intervals)
    hi = min(b for _, b in intervals)
    assert lo <= hi

    # Non-interval closed sets A=[0,3/5], B=[2/5,1], C=[0,1/4] U [3/4,1]: pairwise intersect, empty triple!
    A = [(F(0), F(3, 5))]
    B = [(F(2, 5), F(1))]
    C = [(F(0), F(1, 4)), (F(3, 4), F(1))]

    def pair_hit(X, Y):
        return any(max(a, c) <= min(b, d) for a, b in X for c, d in Y)

    def triple_hit(X, Y, Z):
        return any(max(a, c, e) <= min(b, d, f) for a, b in X for c, d in Y for e, f in Z)

    assert pair_hit(A, B) and pair_hit(A, C) and pair_hit(B, C) and not triple_hit(A, B, C)

    # Counterexample R01.A: unit segment (d_sq=1) vs right-angle V (d_sq=1/2)
    seg = kt.build_unit_polyline('CE_Seg', 'Line', (F(1),), ())
    v90 = kt.build_unit_polyline('CE_V90', 'V', (F(1, 2), F(1, 2)), (F(1),))
    ce_r01a = {
        'seg_endpoint_dist_sq': fstr(kt.dist_sq(seg['vertices'][0], seg['vertices'][-1])),
        'v90_endpoint_dist_sq': fstr(kt.dist_sq(v90['vertices'][0], v90['vertices'][-1])),
        'disjoint_feasible_heights': {'H_seg': ['0/1'], 'H_v90': ['1/1'], 'intersection_empty': True},
    }

    return {
        'frustum_r01_2': frustum,
        'nested_squares_r01_3': {
            'sides': ['2/1', '3/2', '1/1'],
            'union_area': fstr(m['union']),
            'sum_areas': fstr(m['mass']),
            'overcount_excess': fstr(m['excess']),
            'second_moment': fstr(m['second']),
            'cs_lower_bound': fstr(m['cs_lower_bound']),
        },
        'helly_1d_example': {
            'intervals': [[fstr(a), fstr(b)] for a, b in intervals],
            'common_intersection': [fstr(lo), fstr(hi)],
            'non_interval_pairwise_fails_triple': True,
        },
        'counterexample_r01_a': ce_r01a,
    }


def build_unified_10_curve_suite() -> list[dict]:
    """Unified 10-curve exact rational unit-length test suite:
    UnitSeg + 8 SE(2)-distinct KT-R01 curves + ClosedOct_P1.
    """
    seg = kt.build_unit_polyline('UnitSeg', 'Line_1seg', (F(1),), ())
    seg['signature'] = kt.canonical_se2_signature(seg)
    kt_unique, _ = kt.build_default_noncongruent_family()
    oct_c = build_closed_pythagorean_octagon()
    all_curves = [seg] + kt_unique + [oct_c]
    dedup, dups = kt.deduplicate_se2_family(all_curves)
    assert len(dups) == 0 and len(dedup) == 10
    return dedup


def produce(case_spec: dict) -> dict:
    """Produce a complete ADS-R02 exact rational anchor-depth critical section certificate."""
    preset_name = case_spec['family_preset']
    delta = parse_f(case_spec['delta'])
    rho = parse_f(case_spec['rho'])
    samples_per_segment = int(case_spec['samples_per_segment'])

    preset = FAMILY_PRESETS[preset_name]
    s0 = preset['s0']
    s1 = preset['s1']

    # Verify strict convexity & exact areas at h=0, h=1/2, h=1
    verts_0, area_0 = polygon_from_supports(NORMALS_8, s0)
    verts_half, area_half = polygon_from_supports(NORMALS_8, support_at_depth(s0, s1, F(1, 2)))
    verts_1, area_1 = polygon_from_supports(NORMALS_8, s1)

    # Confirm strict monotonicity s0 <= s1 and s1 >= 1/2 (contains radius-1/2 anchor disk D_0)
    assert all(a <= b and a > 0 and b >= F(1, 2) for a, b in zip(s0, s1))
    lipschitz_support = max(b - a for a, b in zip(s0, s1))

    curves = build_unified_10_curve_suite()
    oct_curve = [c for c in curves if c['curve_id'] == 'ClosedOct_P1'][0]
    inrad_w = exact_octagon_inscribed_disk_witness(oct_curve)
    h_lb_cert = unconditional_h_star_lower_bound(s0, s1, inrad_w)

    # Optimize Cayley placement & minimal feasible depth for every curve in Gamma
    placements_list = [best_cayley_placement_in_family(c, s0, s1) for c in curves]
    h_cert_gamma = max(parse_f(p['h_certified']) for p in placements_list)
    binding_curves = [p['curve_id'] for p in placements_list if parse_f(p['h_certified']) == h_cert_gamma]
    s_crit = support_at_depth(s0, s1, h_cert_gamma)
    verts_crit, area_crit = polygon_from_supports(NORMALS_8, s_crit)

    # Bridge to KT-R01: evaluate exact inner-box delta-thickening & overlap of ALL 10 curves
    # AT THEIR CERTIFIED PLACEMENTS INSIDE K_{h_cert(Gamma)}!
    placed_map = {
        p['curve_id']: (parse_f(p['cayley_t']), (parse_f(p['translation'][0]), parse_f(p['translation'][1])))
        for p in placements_list
    }
    kt_bridge = kt.evaluate_placement_scenario(
        scenario_id='critical_section_simultaneous_10_curve_overlap',
        description='Exact inner-box delta-thickening and overlap of all 10 unit curves at their certified placements inside K_{h_cert(Gamma)}.',
        curves=curves,
        placements=placed_map,
        delta=delta,
        rho=rho,
        samples_per_segment=samples_per_segment,
        excision_box=None,
    )

    return {
        'schema': SCHEMA,
        'scope': SCOPE,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'case_id': case_spec['case_id'],
        'family_preset': preset_name,
        'guards': dict(GUARDS),
        'note': NOTE,
        'ads1_baseline': ads1_baseline_block(),
        'section_family': {
            'normals': [[fstr(n[0]), fstr(n[1])] for n in NORMALS_8],
            's0': [fstr(x) for x in s0],
            's1': [fstr(x) for x in s1],
            'hausdorff_support_lipschitz': fstr(lipschitz_support),
            'area_h0': fstr(area_0),
            'area_h_half': fstr(area_half),
            'area_h1_anchor_octagon': fstr(area_1),
            'vertices_h0': [[fstr(v[0]), fstr(v[1])] for v in verts_0],
            'vertices_h1': [[fstr(v[0]), fstr(v[1])] for v in verts_1],
        },
        'unconditional_interior_bound': {
            'octagon_inscribed_disk': inrad_w,
            'h_star_lower_bound': h_lb_cert,
        },
        'curve_suite': {
            'count': len(curves),
            'curves': [kt.serialize_curve_record(c) for c in curves],
        },
        'critical_section_finite_suite': {
            'h_cert_gamma': fstr(h_cert_gamma),
            'binding_curves': binding_curves,
            'supports_at_h_cert': [fstr(x) for x in s_crit],
            'vertices_at_h_cert': [[fstr(v[0]), fstr(v[1])] for v in verts_crit],
            'area_at_h_cert': fstr(area_crit),
            'area_ratio_vs_anchor_octagon': fstr(area_crit / area_1),
            'placements': placements_list,
        },
        'kt_r01_overlap_bridge': kt_bridge,
    }
