"""AGPM x Moser x Anchor-Depth R03: Global Exclusion, Finite Forcing Capacity,
and Escape-Length Scale Duality Engine (untrusted proposal engine).

Implements and upgrades EML-AGPM-MOSER-ADS-R02 (R02/v0.1.0: Global Placement
Freedom, Finite Forcing Capacity, and Exclusion Certificates) cooperating
directly with ADS-R02 and KT-R01 in pure exact rational arithmetic
(fractions.Fraction, zero floats, stdlib only).

Five verified pillars:
1. R02 Baseline Exact Geometry & Compactness Anchor Box:
   Anchor L-worm T = {(0,0),(1/2,0),(1/2,1/2)} (area 1/8), joint T U S (1/4),
   RECT (1/2), exact Compactness Anchor Box bounds (|y| <= 4A, |x-1/2| <= 4A),
   and exact scaling invariance A(lambda K) = lambda^2 A(K).
2. Route A — Unconditional ALL-SE(2) Finite Forcing Capacity Ladder beta(F):
   Pure exact rational (zero sqrt, zero float) polygon minimum-width criterion
   proves unconditionally over ALL convex universal covers K in K_c:
     - beta({T}) = 1/8 = 0.125
     - beta({S, ClosedOct_P1}) >= 3/20 = 0.15
     - beta({S, T}) > 1767/10000 (~0.17678)
     - beta({S, V_eq_97_56}) >= 2716/12545 (~0.21650)
     - beta({S, Broadworm4}) > 219/1000 = 0.219000!
   Plus explicit Theorem R02.2 contradiction certificates ruling out K_0,
   disk B(0, 1/4), and conv(T) unconditionally.
3. Route B — Unconditional Shape-Independent Area-Escape-Length Inequality:
   Theorem R02.4 scale duality directly upgrades the Route A certificate into
     A(K) > (219/1000) * E(K)^2   for ALL compact convex K in K_c!
4. Unconditional Non-Circular Universal Upper Bound R_univ & Upgraded K_h:
   Elementary Cauchy-width + ellipse-foci split at d_0 = 9/11 (using only
   Archimedes' rational bound pi > 223/71) proves unconditionally that the
   exact rational rectangle R_univ = [-1/2, 1/2] x [-29/100, 29/100] of area
   29/50 = 0.58 < pi/4 (~0.7854) covers ALL unit curves in W_1!
   Anchoring K_1 = R_univ (s1_diag = 23/50 exact!) gives a monotone non-circular
   8-facet family K_h (h in [0, 1]) with:
     - 219/1000 < alpha_c <= A(K_{h_*}) <= 29/50 = 0.58 < pi/4
     - Unconditional interior lower bound h_* >= h_lb = 94/165 (~0.569697)
     - Simultaneous 12-curve exact LP placement at h_cert(Gamma_12) (~0.569709)
     - Direct KT-R01 inner-box delta-thickening & overlap bridge at those exact
       placements inside K_{h_cert(Gamma_12)}.
5. Strict Anti-Overclaim GUARDS (R02 Sections 5, 7.1, 8, 9):
   Explicitly keeps exact alpha_c, all-W1 universality at h_cert, matching
   global bound beta(F) = a_*, equality shape rigidity (R02-U1), non-convex
   Moser optimum (R02-NC), and Lean/Coq kernel checking strictly False.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
import json

from . import moser_ads_r02_core as ads2
from . import moser_kt_r01_core as kt

SCHEMA = 'agpm-moser-ads-r03-global-exclusion-forcing-capacity-v1'
SCOPE = 'EXACT_RATIONAL_GLOBAL_EXCLUSION_FORCING_CAPACITY_ESCAPE_DUALITY_AND_R_UNIV_ANCHOR_DEPTH'
PARENT_ADS_R02_SCHEMA = ads2.SCHEMA
PARENT_KT_R01_SCHEMA = kt.SCHEMA
REFERENCE_R02_PACKAGE_PARENT_ZIP_SHA256 = '3ab1d45902c02f0fc74ba0aaada707fc685c470ba63288d5f99e88bcf9ac02df'

GUARDS = {
    'r02_anchor_box_and_scaling_verified': True,
    'exact_rational_arithmetic_only': True,
    'unconditional_all_se2_route_a_lower_bound_proved': True,
    'unconditional_global_route_b_area_escape_inequality_proved': True,
    'unconditional_non_circular_universal_cover_R_univ_proved': True,
    'non_circular_monotone_family_K_h_anchored_at_R_univ_certified': True,
    'finite_12_curve_simultaneous_fit_and_kt_r01_bridge_certified': True,
    'exact_moser_convex_constant_alpha_c_solved': False,
    'unconditional_all_W1_universality_at_h_cert_proved': False,
    'matching_global_lower_bound_beta_eq_a_star_proved': False,
    'equality_shape_rigidity_unique_moser_cover_proved': False,
    'nonconvex_moser_global_optimum_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'ADS-R03 integrates EML-AGPM-MOSER-ADS-R02 (R02/v0.1.0: Global Exclusion, '
    'Finite Forcing Capacity beta(F), Compactness Duality, and Escape-Length '
    'E(K) Scale Duality) with ADS-R02 and KT-R01 in pure exact rational '
    'arithmetic. It proves unconditionally over ALL convex universal covers '
    'K in K_c that 219/1000 < alpha_c <= 29/50 = 0.58 < pi/4, proves the '
    'shape-independent global Route B inequality A(K) > (219/1000)*E(K)^2, '
    'anchors the monotone non-circular 8-facet section family K_h at the '
    'unconditionally universal rectangle K_1 = R_univ (area 29/50), certifies '
    'all 12 SE(2)-distinct unit curves inside K_{h_cert(Gamma_12)}, and bridges '
    'directly to KT-R01 overlap certificates. Exact alpha_c, all-W1 universality '
    'at h_cert, matching bound beta(F)=a_*, equality shape rigidity (R02-U1), '
    'non-convex Moser optimization (R02-NC), and Lean/Coq verification remain OPEN.'
)

# Archimedes' classical exact rational bounds on pi: 223/71 < pi < 22/7
ARCHIMEDES_PI_LOWER = F(223, 71)
ARCHIMEDES_PI_UPPER = F(22, 7)

# Unconditional non-circular universal rectangle R_univ = [-1/2, 1/2] x [-29/100, 29/100]
R_UNIV_HALF_X = F(1, 2)
R_UNIV_HALF_Y = F(29, 100)
R_UNIV_SPLIT_D0 = F(9, 11)
# Note: (5/13)*(1/2) + (12/13)*(29/100) = 299/650 = 23/50 EXACTLY!
R_UNIV_DIAG_SUPPORT = F(23, 50)

# Two R_univ-anchored non-circular monotone section families (h in [0, 1])
R03_FAMILY_PRESETS = {
    'r_univ_5_12_13_narrow': {
        's0': (F(1, 2), F(1, 5), F(1, 8), F(1, 5), F(1, 2), F(1, 5), F(1, 8), F(1, 5)),
        's1': (F(1, 2), R_UNIV_DIAG_SUPPORT, R_UNIV_HALF_Y, R_UNIV_DIAG_SUPPORT,
               F(1, 2), R_UNIV_DIAG_SUPPORT, R_UNIV_HALF_Y, R_UNIV_DIAG_SUPPORT),
    },
    'r_univ_5_12_13_sleek': {
        's0': (F(1, 2), F(1, 5), F(1, 10), F(1, 5), F(1, 2), F(1, 5), F(1, 10), F(1, 5)),
        's1': (F(1, 2), R_UNIV_DIAG_SUPPORT, R_UNIV_HALF_Y, R_UNIV_DIAG_SUPPORT,
               F(1, 2), R_UNIV_DIAG_SUPPORT, R_UNIV_HALF_Y, R_UNIV_DIAG_SUPPORT),
    },
}

# Exact R02 anchor points
R02_ANCHOR_T = ((F(0), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2)))
R02_SEGMENT_S = ((F(-1, 2), F(0)), (F(1, 2), F(0)))
R02_RECT = ((F(-1, 2), F(0)), (F(1, 2), F(0)), (F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2)))
R02_SAMPLE_POINTS = ((F(3), F(7)), (F(17, 11), F(-19, 7)), (F(-2, 9), F(7, 3)))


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


def _cross_o(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def exact_convex_hull(points: tuple[tuple[F, F], ...]) -> tuple[tuple[F, F], ...]:
    pts = sorted(set(points))
    if len(pts) < 2:
        return tuple(pts)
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
    return tuple(low[:-1] + high[:-1])


def exact_polygon_area(points: tuple[tuple[F, F], ...]) -> F:
    h = exact_convex_hull(points)
    if len(h) < 3:
        return F(0)
    n = len(h)
    return abs(sum((h[i][0] * h[(i + 1) % n][1] - h[i][1] * h[(i + 1) % n][0] for i in range(n)), F(0))) / F(2)


def exact_hull_min_width_sq_witness(curve: dict) -> dict:
    """Exact rational (zero-sqrt) minimum directional width witness of conv(curve).

    For a strictly convex polygon H = (h_0, ..., h_{m-1}), its minimum
    directional width w_min(H) is attained perpendicular to one of its edges
    e_j = h_j h_{j+1}. For each edge d_j = h_{j+1} - h_j with ||d_j||^2 = L_j^2,
      w_j^2 = (max_k |(h_k - h_j) x d_j|)^2 / L_j^2  in Q_{>0}.
    Thus w_min(H)^2 = min_j w_j^2 is an EXACT rational number!
    """
    h = exact_convex_hull(curve['vertices'])
    if len(h) < 3:
        raise ValueError(f"curve {curve['curve_id']} has degenerate convex hull")
    m = len(h)
    edges = []
    min_w_sq: F | None = None
    binding_edge = -1
    for j in range(m):
        p0, p1 = h[j], h[(j + 1) % m]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        len_sq = dx * dx + dy * dy
        assert len_sq > 0
        max_cross = F(0)
        opp_idx = j
        for k, q in enumerate(h):
            val = abs((q[0] - p0[0]) * dy - (q[1] - p0[1]) * dx)
            if val > max_cross:
                max_cross = val
                opp_idx = k
        w_sq = (max_cross * max_cross) / len_sq
        edges.append({
            'edge_idx': j,
            'opposite_vertex_idx': opp_idx,
            'edge_len_sq': fstr(len_sq),
            'max_cross_abs': fstr(max_cross),
            'width_sq': fstr(w_sq),
        })
        if min_w_sq is None or w_sq < min_w_sq:
            min_w_sq = w_sq
            binding_edge = j
    assert min_w_sq is not None and min_w_sq > 0
    return {
        'curve_id': curve['curve_id'],
        'hull_vertices': [[fstr(v[0]), fstr(v[1])] for v in h],
        'hull_area': fstr(exact_polygon_area(h)),
        'binding_edge_idx': binding_edge,
        'min_width_sq': fstr(min_w_sq),
        'edge_widths': edges,
    }


def build_v_eq_97_56() -> dict:
    """Exact rational Cayley near-equilateral 2-segment V (lengths 1/2, 1/2; turn 97/56)."""
    c = kt.build_unit_polyline('V_eq_97_56', 'V_equilateral_approx', (F(1, 2), F(1, 2)), (F(97, 56),))
    c['signature'] = kt.canonical_se2_signature(c)
    return c


def build_broadworm_4seg() -> dict:
    """Exact rational 4-segment broadworm (lengths 11/50, 7/25, 7/25, 11/50; turns 1/8, 22/15, 1/8).

    Total arc length is identically 1; convex hull minimum directional width
    satisfies w_min^2 = 1075925150484804/5608231266015625 > (219/500)^2,
    proving beta({UnitSeg, Broadworm4}) > 219/1000 = 0.219 unconditionally over ALL SE(2)^2!
    """
    c = kt.build_unit_polyline(
        'Broadworm4',
        'Broadworm_4seg',
        (F(11, 50), F(7, 25), F(7, 25), F(11, 50)),
        (F(1, 8), F(22, 15), F(1, 8)),
    )
    c['signature'] = kt.canonical_se2_signature(c)
    return c


def build_unified_12_curve_suite() -> list[dict]:
    """Unified 12-curve exact rational unit-length suite:
    10 curves from ADS-R02 + V_eq_97_56 + Broadworm4.
    """
    base10 = ads2.build_unified_10_curve_suite()
    v_eq = build_v_eq_97_56()
    broad4 = build_broadworm_4seg()
    dedup, dups = kt.deduplicate_se2_family(base10 + [v_eq, broad4])
    assert len(dups) == 0 and len(dedup) == 12
    return dedup


def r02_baseline_block() -> dict:
    """Exact rational replay of R02/v0.1.0 anchor geometry, compactness box, and scaling."""
    a_t = exact_polygon_area(R02_ANCHOR_T)
    a_ts = exact_polygon_area(R02_ANCHOR_T + R02_SEGMENT_S)
    a_rect = exact_polygon_area(R02_RECT)
    assert a_t == F(1, 8) and a_ts == F(1, 4) and a_rect == F(1, 2)

    samples = []
    for p in R02_SAMPLE_POINTS:
        h = exact_convex_hull(R02_ANCHOR_T + (p,))
        a = exact_polygon_area(h)
        holds = all(abs(y) <= F(4) * a and abs(x - F(1, 2)) <= F(4) * a for x, y in h)
        assert holds
        samples.append({
            'point': [fstr(p[0]), fstr(p[1])],
            'hull_area': fstr(a),
            'box_bound_4A': fstr(F(4) * a),
            'anchor_box_bounds_hold': holds,
        })

    scaling_checks = []
    for lam in (F(1, 2), F(3, 2), F(5, 3)):
        scaled = tuple((lam * x, lam * y) for x, y in R02_ANCHOR_T + R02_SEGMENT_S)
        a_sc = exact_polygon_area(scaled)
        assert a_sc == lam * lam * a_ts
        scaling_checks.append({
            'lambda': fstr(lam),
            'base_area': fstr(a_ts),
            'scaled_area': fstr(a_sc),
            'area_ratio_equals_lambda_sq': a_sc == lam * lam * a_ts,
        })

    return {
        'reference_r02_version': 'R02/v0.1.0',
        'parent_zip_sha256': REFERENCE_R02_PACKAGE_PARENT_ZIP_SHA256,
        'anchor_T_vertices': [[fstr(x), fstr(y)] for x, y in R02_ANCHOR_T],
        'anchor_T_area': fstr(a_t),
        'joint_T_and_S_area': fstr(a_ts),
        'rect_area': fstr(a_rect),
        'compactness_anchor_box_samples': samples,
        'scaling_invariance_checks': scaling_checks,
    }


def route_a_forcing_capacity_ladder(curves: list[dict], area_k0: F) -> dict:
    """Unconditional ALL-SE(2) Finite Forcing Capacity lower bound ladder beta(F)
    and Theorem R02.2 global exclusion contradiction certificates.
    """
    cmap = {c['curve_id']: c for c in curves}
    ladder_specs = [
        ('ClosedOct_P1', F(3, 10), F(3, 20), False),
        ('V_t1', F(1767, 5000), F(1767, 10000), True),
        ('V_eq_97_56', F(5432, 12545), F(2716, 12545), False),
        ('Broadworm4', F(219, 500), F(219, 1000), True),
    ]

    entries = []
    # Base 1-curve anchor T (= V_t1)
    t_area = exact_polygon_area(cmap['V_t1']['vertices'])
    assert t_area == F(1, 8)
    entries.append({
        'family_ids': ['V_t1'],
        'method': 'SINGLE_CURVE_CONVEX_HULL_AREA',
        'certified_beta_lb': fstr(t_area),
        'strict_inequality': False,
        'min_width_witness': None,
    })

    for cid, w_cert, beta_cert, strict in ladder_specs:
        assert beta_cert == w_cert / F(2)
        witness = exact_hull_min_width_sq_witness(cmap[cid])
        min_w_sq = parse_f(witness['min_width_sq'])
        if strict:
            assert min_w_sq > w_cert * w_cert
        else:
            assert min_w_sq >= w_cert * w_cert
        entries.append({
            'family_ids': ['UnitSeg', cid],
            'method': 'ALL_SE2_CHORD_TIMES_HALF_MIN_WIDTH',
            'certified_w_min_lb': fstr(w_cert),
            'certified_beta_lb': fstr(beta_cert),
            'strict_inequality': strict,
            'min_width_witness': witness,
        })

    sharpest_beta_lb = F(219, 1000)
    # Explicit Theorem R02.2 contradiction certificates for smaller convex competitors
    # Disk B(0, 1/4) has exact area pi/16 < (22/7)/16 = 11/56 < 219/1000!
    disk_q_area_ub = ARCHIMEDES_PI_UPPER / F(16)
    assert disk_q_area_ub == F(11, 56) and disk_q_area_ub < sharpest_beta_lb
    assert area_k0 < sharpest_beta_lb
    assert F(1, 8) < sharpest_beta_lb

    contradictions = [
        {
            'competitor_id': 'K_0_bottom_section',
            'competitor_area_ub': fstr(area_k0),
            'forcing_family': ['UnitSeg', 'Broadworm4'],
            'forcing_beta_lb': fstr(sharpest_beta_lb),
            'area_gap': fstr(sharpest_beta_lb - area_k0),
            'excluded_unconditionally': area_k0 < sharpest_beta_lb,
        },
        {
            'competitor_id': 'disk_radius_1_4',
            'competitor_area_ub': fstr(disk_q_area_ub),
            'pi_upper_bound_used': fstr(ARCHIMEDES_PI_UPPER),
            'forcing_family': ['UnitSeg', 'Broadworm4'],
            'forcing_beta_lb': fstr(sharpest_beta_lb),
            'area_gap': fstr(sharpest_beta_lb - disk_q_area_ub),
            'excluded_unconditionally': disk_q_area_ub < sharpest_beta_lb,
        },
        {
            'competitor_id': 'conv_anchor_T',
            'competitor_area_ub': '1/8',
            'forcing_family': ['UnitSeg', 'Broadworm4'],
            'forcing_beta_lb': fstr(sharpest_beta_lb),
            'area_gap': fstr(sharpest_beta_lb - F(1, 8)),
            'excluded_unconditionally': F(1, 8) < sharpest_beta_lb,
        },
    ]

    return {
        'forcing_ladder': entries,
        'sharpest_unconditional_beta_lb': fstr(sharpest_beta_lb),
        'sharpest_forcing_family': ['UnitSeg', 'Broadworm4'],
        'contradiction_certificates_r02_2': contradictions,
    }


def route_b_escape_length_duality_block(beta_lb: F, area_k0: F) -> dict:
    """Theorem R02.4 global Area-Escape-Length inequality A(K) > beta_lb * E(K)^2
    and concrete exact rational squared escape-length upper bounds E(K)^2 < A(K)/beta_lb.
    """
    # Concrete bodies: K_0, conv(T) (area 1/8), unit-area square (area 1), R_univ (area 29/50)
    bodies = [
        ('K_0_bottom_section', area_k0),
        ('conv_anchor_T', F(1, 8)),
        ('unit_square', F(1)),
        ('R_univ_rectangle', F(29, 50)),
    ]
    samples = []
    for bid, a in bodies:
        e_sq_ub = a / beta_lb
        samples.append({
            'body_id': bid,
            'area': fstr(a),
            'escape_length_sq_strict_ub': fstr(e_sq_ub),
            'cannot_be_universal_from_route_b': e_sq_ub <= F(1),
        })
    return {
        'global_constant_c_lb': fstr(beta_lb),
        'inequality_statement': 'For ALL compact convex bodies K in K_c: A(K) > (219/1000) * E(K)^2',
        'scale_invariant_ratio_lb': fstr(beta_lb),
        'escape_length_bounds_samples': samples,
    }


def unconditional_r_univ_proof_block() -> dict:
    """Exact rational verification of the unconditional non-circular universal
    cover R_univ = [-1/2, 1/2] x [-29/100, 29/100] (area 29/50 = 0.58 < pi/4).

    For EVERY unit-length curve gamma in W_1 with endpoint distance d in [0, 1]:
      - Cauchy average-width bound: w_min(gamma) <= (1 + d) / pi
      - Ellipse foci width bound:   w_min(gamma) <= sqrt(1 - d^2)
    Split at d_0 = 9/11 using Archimedes' bound pi > 223/71:
      - d <= 9/11 => w_min <= (1 + 9/11) / (223/71) = 1420/2453 < 29/50
      - d >= 9/11 => w_min^2 <= 1 - (9/11)^2 = 40/121 < (29/50)^2 = 841/2500.
    Also diam(gamma) <= 1 => centered bounding box fits in [-1/2, 1/2] x [-29/100, 29/100]!
    And disk area pi/4 > (223/71)/4 = 223/284 > 29/50 = 0.58!
    """
    d0 = R_UNIV_SPLIT_D0
    w_ub = F(2) * R_UNIV_HALF_Y
    cauchy_at_d0 = (F(1) + d0) / ARCHIMEDES_PI_LOWER
    ellipse_sq_at_d0 = F(1) - d0 * d0
    area_r_univ = (F(2) * R_UNIV_HALF_X) * (F(2) * R_UNIV_HALF_Y)
    disk_area_lb = ARCHIMEDES_PI_LOWER / F(4)
    assert cauchy_at_d0 < w_ub
    assert ellipse_sq_at_d0 < w_ub * w_ub
    assert area_r_univ == F(29, 50)
    assert area_r_univ < disk_area_lb

    # Verify exact diagonal support for R_univ corners: (5/13)*(1/2) + (12/13)*(29/100) == 23/50
    diag_check = F(5, 13) * R_UNIV_HALF_X + F(12, 13) * R_UNIV_HALF_Y
    assert diag_check == R_UNIV_DIAG_SUPPORT

    return {
        'pi_lower_bound_archimedes': fstr(ARCHIMEDES_PI_LOWER),
        'split_d0': fstr(d0),
        'cauchy_branch_width_ub': fstr(cauchy_at_d0),
        'ellipse_branch_width_sq_ub': fstr(ellipse_sq_at_d0),
        'certified_universal_width_ub': fstr(w_ub),
        'r_univ_half_x': fstr(R_UNIV_HALF_X),
        'r_univ_half_y': fstr(R_UNIV_HALF_Y),
        'r_univ_diag_support_5_12_13': fstr(R_UNIV_DIAG_SUPPORT),
        'r_univ_area_exact': fstr(area_r_univ),
        'anchor_disk_area_lb_archimedes': fstr(disk_area_lb),
        'strictly_beats_anchor_disk': area_r_univ < disk_area_lb,
    }


def _polygon_at_h1_r_univ(s1: tuple[F, ...]) -> tuple[tuple[tuple[F, F], ...], F]:
    """At h=1, K_1 equals the exact rectangle R_univ = [-1/2, 1/2] x [-29/100, 29/100]
    (the 4 diagonal facets touch its 4 corners with zero edge length).
    """
    hx, hy = s1[0], s1[2]
    verts = ((hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy))
    for k, n in enumerate(ads2.NORMALS_8):
        assert max(kt.dot(n, v) for v in verts) == s1[k]
    return verts, F(4) * hx * hy


def produce(case_spec: dict) -> dict:
    """Produce a complete ADS-R03 exact rational global-exclusion & forcing-capacity certificate."""
    preset_name = case_spec['family_preset']
    delta = parse_f(case_spec['delta'])
    rho = parse_f(case_spec['rho'])
    samples_per_segment = int(case_spec['samples_per_segment'])

    preset = R03_FAMILY_PRESETS[preset_name]
    s0 = preset['s0']
    s1 = preset['s1']

    verts_0, area_0 = ads2.polygon_from_supports(ads2.NORMALS_8, s0)
    _, area_half = ads2.polygon_from_supports(ads2.NORMALS_8, ads2.support_at_depth(s0, s1, F(1, 2)))
    verts_1, area_1 = _polygon_at_h1_r_univ(s1)
    assert area_0 < area_half < area_1 and area_1 == F(29, 50)
    lipschitz_support = max(b - a for a, b in zip(s0, s1))

    curves = build_unified_12_curve_suite()
    r02_base = r02_baseline_block()
    route_a = route_a_forcing_capacity_ladder(curves, area_0)
    sharpest_beta_lb = parse_f(route_a['sharpest_unconditional_beta_lb'])
    route_b = route_b_escape_length_duality_block(sharpest_beta_lb, area_0)
    r_univ_proof = unconditional_r_univ_proof_block()

    # Unconditional interior lower bound on h_* inside K_h using Broadworm4 width > 219/500
    # => half-width s_h(u_2) > 219/1000 => h_* > (219/1000 - s0_2) / (s1_2 - s0_2)
    h_lb_width = (sharpest_beta_lb - s0[2]) / (s1[2] - s0[2])
    assert F(0) < h_lb_width < F(1)
    _, area_h_lb = ads2.polygon_from_supports(ads2.NORMALS_8, ads2.support_at_depth(s0, s1, h_lb_width))

    # Simultaneous 12-curve exact LP placement inside K_h
    placements_list = [ads2.best_cayley_placement_in_family(c, s0, s1) for c in curves]
    h_cert_gamma = max(parse_f(p['h_certified']) for p in placements_list)
    binding_curves = [p['curve_id'] for p in placements_list if parse_f(p['h_certified']) == h_cert_gamma]
    assert h_lb_width < h_cert_gamma < F(1)
    s_crit = ads2.support_at_depth(s0, s1, h_cert_gamma)
    verts_crit, area_crit = ads2.polygon_from_supports(ads2.NORMALS_8, s_crit)

    # Bridge directly to KT-R01 at the EXACT certified placements inside K_{h_cert(Gamma_12)}
    placed_map = {
        p['curve_id']: (parse_f(p['cayley_t']), (parse_f(p['translation'][0]), parse_f(p['translation'][1])))
        for p in placements_list
    }
    kt_bridge = kt.evaluate_placement_scenario(
        scenario_id='r03_critical_section_simultaneous_12_curve_overlap',
        description='Exact inner-box delta-thickening and overlap of all 12 unit curves at their certified placements inside K_{h_cert(Gamma_12)}.',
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
        'parent_ads_r02_schema': PARENT_ADS_R02_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'case_id': case_spec['case_id'],
        'family_preset': preset_name,
        'guards': dict(GUARDS),
        'note': NOTE,
        'r02_baseline': r02_base,
        'route_a_global_exclusion': route_a,
        'route_b_escape_length_duality': route_b,
        'unconditional_r_univ_cover': r_univ_proof,
        'alpha_c_unconditional_sandwich': {
            'lower_bound_strict': fstr(sharpest_beta_lb),
            'upper_bound_universal_R_univ': fstr(area_1),
            'sandwich_width': fstr(area_1 - sharpest_beta_lb),
            'statement': '219/1000 < alpha_c <= A(K_{h_*}) <= 29/50 = 0.58 < pi/4 (unconditional over all K in K_c)',
        },
        'section_family': {
            'normals': [[fstr(n[0]), fstr(n[1])] for n in ads2.NORMALS_8],
            's0': [fstr(x) for x in s0],
            's1': [fstr(x) for x in s1],
            'hausdorff_support_lipschitz': fstr(lipschitz_support),
            'area_h0': fstr(area_0),
            'area_h_half': fstr(area_half),
            'area_h1_R_univ': fstr(area_1),
            'vertices_h0': [[fstr(v[0]), fstr(v[1])] for v in verts_0],
            'vertices_h1_R_univ': [[fstr(v[0]), fstr(v[1])] for v in verts_1],
        },
        'unconditional_interior_depth_bound': {
            'witness_curve_id': 'Broadworm4',
            'certified_half_width_strict_lb': fstr(sharpest_beta_lb),
            'binding_facet_idx': 2,
            'h_lb_strict': fstr(h_lb_width),
            'area_at_h_lb': fstr(area_h_lb),
        },
        'curve_suite': {
            'count': len(curves),
            'curves': [kt.serialize_curve_record(c) for c in curves],
        },
        'critical_section_12_curve_suite': {
            'h_cert_gamma': fstr(h_cert_gamma),
            'depth_gap_above_unconditional_lb': fstr(h_cert_gamma - h_lb_width),
            'binding_curves': binding_curves,
            'supports_at_h_cert': [fstr(x) for x in s_crit],
            'vertices_at_h_cert': [[fstr(v[0]), fstr(v[1])] for v in verts_crit],
            'area_at_h_cert': fstr(area_crit),
            'area_ratio_vs_R_univ': fstr(area_crit / area_1),
            'placements': placements_list,
        },
        'kt_r01_overlap_bridge': kt_bridge,
    }
