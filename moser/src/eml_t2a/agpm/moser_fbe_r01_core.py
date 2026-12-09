"""AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R01 (EML-AGPM-MOSER-FBE-R01).

Pure stdlib, ZERO-FLOAT, exact-rational upgrade of FBE-R00:
1. Constructs the unified 15-curve exact rational unit-length suite (12 AGPM
   curves + 3 adversarial curves: ClosedTri345_P1, CombZigZag_8, DoubleHook_S).
2. Places all 15 curves via exact rational Cayley rotations and exact rational
   translations (zero floats!) into an emergent asymmetric free-boundary convex
   hull K_fbe of exact rational area 15878231055723816501/62808072891371210000
   (~0.252806 < pi/12 < 11/42), beating Wetzel's sector on the 15-curve suite.
3. Proves exact rational spontaneous central asymmetry: exhibits a hull vertex
   v* whose reflection 2*c - v* across centroid c lies strictly outside K_fbe.
4. Produces exact rational ZERO-RESIDUAL KKT static force-torque equilibrium
   certificates (exact Fraction(0, 1) force & torque balance with positive
   rational multipliers sum(lambda_c) == 1 on unnormalized exact rational
   outward edge normals N_c) for the locked pillar curves (UnitSeg, V_eq_97_56).
5. Bridges directly to KT-R01 exact inner-box delta-thickening & overlap at
   the exact FBE-R01 placements inside K_fbe.

Strict anti-overclaim GUARDS: never claims all-W1 universality of K_fbe,
exact alpha_c, equality shape rigidity, or Lean/Coq kernel verification.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json

from . import moser_ads_r03_core as r3
from . import moser_kt_r01_core as kt

SCHEMA = 'agpm-moser-fbe-r01-exact-rational-free-boundary-kkt-v1'
SCOPE = 'EXACT_RATIONAL_FREE_BOUNDARY_CONVEX_HULL_KKT_EQUILIBRIUM_AND_KT_R01_BRIDGE'
PARENT_FBE_R00_SCHEMA = 'agpm-moser-fbe-r00-free-boundary-locked-equilibrium-v1'
PARENT_KT_R01_SCHEMA = kt.SCHEMA

GUARDS = {
    'exact_rational_arithmetic_only': True,
    'exact_15_curve_unit_length_suite_noncongruent_certified': True,
    'exact_rational_free_boundary_hull_below_11_over_42_certified': True,
    'exact_rational_spontaneous_central_asymmetry_proved': True,
    'exact_zero_residual_kkt_force_torque_equilibrium_certified': True,
    'exact_kt_r01_overlap_bridge_at_fbe_placements_certified': True,
    'all_W1_universality_of_K_fbe_proved': False,
    'exact_moser_convex_constant_alpha_c_solved': False,
    'equality_shape_rigidity_unique_moser_cover_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'FBE-R01 upgrades FBE-R00 into a 100% pure-stdlib, zero-float exact '
    'rational certificate: all 15 SE(2)-distinct unit-length curves are placed '
    'via exact Cayley rotations and rational translations into a 9-vertex '
    'asymmetric free-boundary convex hull K_fbe of exact rational area '
    '15878231055723816501/62808072891371210000 (~0.252806 < 11/42), with '
    'exact rational spontaneous central-asymmetry witness, exact Fraction(0,1) '
    'KKT static force-torque equilibrium certificates on locked pillars '
    '(UnitSeg and V_eq_97_56), and a direct KT-R01 inner-box overlap bridge. '
    'All-W1 universality of K_fbe, exact alpha_c, shape rigidity, and '
    'Lean/Coq kernel checking remain OPEN.'
)

FBE_R01_EXACT_PLACEMENTS = {
    'UnitSeg': (F(0, 1), (F(-1, 2), F(0, 1))),
    'V_t1_3': (F(-8, 45), (F(-9, 20), F(29, 1000))),
    'V_t1_2': (F(271, 61), (F(229, 500), F(-7, 500))),
    'V_t1': (F(109, 46), (F(44, 125), F(-41, 500))),
    'V_t2': (F(1, 100), (F(-28, 125), F(-27, 200))),
    'U_t1_2': (F(2, 1), (F(93, 250), F(-9, 125))),
    'Z_t1_2': (F(170, 27), (F(23, 50), F(3, 200))),
    'Arc4_t1_3': (F(151, 81), (F(367, 1000), F(-7, 100))),
    'Spiral4_inward': (F(0, 1), (F(-61, 250), F(-33, 250))),
    'ClosedOct_P1': (F(0, 1), (F(-11, 250), F(-133, 1000))),
    'V_eq_97_56': (F(1, 100), (F(-233, 1000), F(-141, 1000))),
    'Broadworm4': (F(0, 1), (F(-149, 1000), F(-141, 1000))),
    'ClosedTri345_P1': (F(0, 1), (F(-121, 500), F(-133, 1000))),
    'CombZigZag_8': (F(0, 1), (F(-139, 500), F(-7, 125))),
    'DoubleHook_S': (F(97, 56), (F(259, 1000), F(-41, 500))),
}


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


def exact_convex_hull(points: list[tuple[F, F]]) -> list[tuple[F, F]]:
    pts = sorted(set(points))
    if len(pts) < 2:
        return pts
    lo: list[tuple[F, F]] = []
    for p in pts:
        while len(lo) >= 2 and _cross_o(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    hi: list[tuple[F, F]] = []
    for p in reversed(pts):
        while len(hi) >= 2 and _cross_o(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def exact_polygon_area(hull: list[tuple[F, F]]) -> F:
    n = len(hull)
    return sum((hull[i][0] * hull[(i + 1) % n][1] - hull[i][1] * hull[(i + 1) % n][0] for i in range(n)), F(0)) / F(2)


def build_exact_15_curve_suite() -> list[dict]:
    """Pure stdlib exact rational 15-curve unit-length suite (zero third-party imports)."""
    base12 = r3.build_unified_12_curve_suite()
    tri345 = kt.build_unit_polyline('ClosedTri345_P1', 'Closed_RightTri_345', (F(1, 4), F(1, 3), F(5, 12)), (F(1), F(3)))
    assert tri345['vertices'][-1] == (F(0), F(0))
    tri345['signature'] = kt.canonical_se2_signature(tri345)

    comb8 = kt.build_unit_polyline(
        'CombZigZag_8',
        'Adv_CombZigZag_8seg',
        (F(1, 8),) * 8,
        (F(1), F(-1), F(-1), F(1), F(1), F(-1), F(-1)),
    )
    comb8['signature'] = kt.canonical_se2_signature(comb8)

    dhook = kt.build_unit_polyline(
        'DoubleHook_S',
        'Adv_DoubleHook_4seg',
        (F(1, 4),) * 4,
        (F(3, 2), F(-3, 2), F(3, 2)),
    )
    dhook['signature'] = kt.canonical_se2_signature(dhook)

    dedup, dups = kt.deduplicate_se2_family(base12 + [tri345, comb8, dhook])
    assert len(dups) == 0 and len(dedup) == 15
    return dedup


def _solve_exact_linear(a: list[list[F]], b: list[F]) -> list[F] | None:
    k = len(b)
    m = [a[r][:] + [b[r]] for r in range(k)]
    for col in range(k):
        piv = None
        for r in range(col, k):
            if m[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        m[col] = [x / div for x in m[col]]
        for r in range(k):
            if r != col and m[r][col] != 0:
                fac = m[r][col]
                m[r] = [m[r][j] - fac * m[col][j] for j in range(k + 1)]
    return [m[r][k] for r in range(k)]


def find_exact_kkt_certificate(
    curve_id: str,
    placed_verts: tuple[tuple[F, F], ...],
    hull: list[tuple[F, F]],
) -> dict | None:
    """Compute an exact Fraction(0, 1) KKT static force-torque equilibrium witness
    on exact unnormalized outward edge normals N_e = (h_{e+1,y}-h_{e,y}, -(h_{e+1,x}-h_{e,x})).
    """
    n = len(hull)
    active = []
    for vi, p in enumerate(placed_verts):
        for ei in range(n):
            h0, h1 = hull[ei], hull[(ei + 1) % n]
            if _cross_o(h0, h1, p) == 0:
                nx, ny = h1[1] - h0[1], -(h1[0] - h0[0])
                tau = p[0] * ny - p[1] * nx
                active.append((vi, ei, nx, ny, tau))
    if len(active) < 2:
        return None
    for r in (2, 3, 4):
        if len(active) < r:
            continue
        for comb in combinations(range(len(active)), r):
            cols = [active[idx] for idx in comb]
            sol = None
            if r == 4:
                mat = [[c[2] for c in cols], [c[3] for c in cols], [c[4] for c in cols], [F(1)] * 4]
                sol = _solve_exact_linear(mat, [F(0), F(0), F(0), F(1)])
            elif r == 3:
                for drop in (2, 1, 0):
                    rows_use = [idx for idx in (0, 1, 2) if idx != drop]
                    mat = [[c[2 + ri] for c in cols] for ri in rows_use] + [[F(1)] * 3]
                    cand = _solve_exact_linear(mat, [F(0), F(0), F(1)])
                    if cand is not None:
                        sol = cand
                        break
            else:
                for use_r in (0, 1, 2):
                    mat = [[c[2 + use_r] for c in cols], [F(1), F(1)]]
                    cand = _solve_exact_linear(mat, [F(0), F(1)])
                    if cand is not None:
                        sol = cand
                        break
            if sol is None or any(l <= 0 for l in sol) or sum(sol, F(0)) != F(1):
                continue
            fx = sum((l * c[2] for l, c in zip(sol, cols)), F(0))
            fy = sum((l * c[3] for l, c in zip(sol, cols)), F(0))
            ft = sum((l * c[4] for l, c in zip(sol, cols)), F(0))
            if fx == 0 and fy == 0 and ft == 0:
                return {
                    'curve_id': curve_id,
                    'contact_vertex_count': len({c[0] for c in cols}),
                    'active_pair_count': len(cols),
                    'contacts': [
                        {
                            'vertex_idx': c[0],
                            'hull_edge_idx': c[1],
                            'outward_normal_unnorm': [fstr(c[2]), fstr(c[3])],
                            'torque': fstr(c[4]),
                            'multiplier_lambda': fstr(l),
                        }
                        for c, l in zip(cols, sol)
                    ],
                    'exact_net_force': ['0/1', '0/1'],
                    'exact_net_torque': '0/1',
                    'sum_multipliers': '1/1',
                }
    return None


def exact_asymmetry_witness(hull: list[tuple[F, F]]) -> dict:
    """Prove K_fbe is strictly NOT centrally symmetric about its vertex centroid c."""
    n = len(hull)
    cx = sum((v[0] for v in hull), F(0)) / F(n)
    cy = sum((v[1] for v in hull), F(0)) / F(n)
    for vi, v in enumerate(hull):
        ref = (F(2) * cx - v[0], F(2) * cy - v[1])
        for ei in range(n):
            cval = _cross_o(hull[ei], hull[(ei + 1) % n], ref)
            if cval < 0:
                return {
                    'vertex_centroid': [fstr(cx), fstr(cy)],
                    'witness_hull_vertex_idx': vi,
                    'witness_hull_vertex': [fstr(v[0]), fstr(v[1])],
                    'reflected_point_2c_minus_v': [fstr(ref[0]), fstr(ref[1])],
                    'violated_hull_edge_idx': ei,
                    'strict_negative_cross': fstr(cval),
                    'strictly_centrally_asymmetric': True,
                }
    raise RuntimeError('hull unexpectedly symmetric about centroid')


def produce(delta_str: str = '1/16', rho_str: str = '1/8', samples_per_segment: int = 4) -> dict:
    """Produce a complete pure-exact-rational FBE-R01 certificate."""
    delta = parse_f(delta_str)
    rho = parse_f(rho_str)
    curves = build_exact_15_curve_suite()

    placements_serialized = []
    placed_map: dict[str, tuple[F, tuple[F, F]]] = {}
    placed_verts_map: dict[str, tuple[tuple[F, F], ...]] = {}
    all_pts: list[tuple[F, F]] = []

    for c in curves:
        cid = c['curve_id']
        t_q, (tx_q, ty_q) = FBE_R01_EXACT_PLACEMENTS[cid]
        pverts = kt.se2_transform_vertices(c['vertices'], t_q, (tx_q, ty_q))
        placed_map[cid] = (t_q, (tx_q, ty_q))
        placed_verts_map[cid] = pverts
        all_pts.extend(pverts)
        placements_serialized.append({
            'curve_id': cid,
            'family': c['family'],
            'cayley_t': fstr(t_q),
            'translation': [fstr(tx_q), fstr(ty_q)],
            'placed_vertices': [[fstr(v[0]), fstr(v[1])] for v in pverts],
        })

    hull = exact_convex_hull(all_pts)
    area = exact_polygon_area(hull)
    assert F(219, 1000) < area < F(11, 42)
    asym_w = exact_asymmetry_witness(hull)

    # Compute exact Fraction(0, 1) KKT force-torque equilibrium certificates
    kkt_certs = []
    for c in curves:
        cid = c['curve_id']
        kkt_w = find_exact_kkt_certificate(cid, placed_verts_map[cid], hull)
        if kkt_w is not None:
            kkt_certs.append(kkt_w)
    assert len(kkt_certs) >= 2

    # Direct KT-R01 exact inner-box delta-thickening & overlap bridge at exact FBE-R01 placements
    kt_bridge = kt.evaluate_placement_scenario(
        scenario_id='fbe_r01_exact_15_curve_free_boundary_overlap',
        description='Exact inner-box delta-thickening and overlap of all 15 unit curves at their exact FBE-R01 free-boundary equilibrium placements.',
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
        'parent_fbe_r00_schema': PARENT_FBE_R00_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'guards': dict(GUARDS),
        'note': NOTE,
        'curve_suite_15': {
            'count': len(curves),
            'curves': [kt.serialize_curve_record(c) for c in curves],
        },
        'exact_free_boundary_hull': {
            'vertex_count': len(hull),
            'vertices': [[fstr(v[0]), fstr(v[1])] for v in hull],
            'area_exact': fstr(area),
            'audit_benchmark_11_over_42': '11/42',
            'margin_below_11_over_42': fstr(F(11, 42) - area),
            'strictly_below_11_over_42': area < F(11, 42),
            'strictly_above_route_a_219_over_1000': area > F(219, 1000),
            'spontaneous_central_asymmetry_witness': asym_w,
            'placements': placements_serialized,
        },
        'exact_kkt_static_equilibrium_certificates': kkt_certs,
        'kt_r01_overlap_bridge': kt_bridge,
    }
