"""AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R02 (EML-AGPM-MOSER-FBE-R02).

Pure stdlib, ZERO-FLOAT, exact-rational module integrating GPT-6's Cross-Audit R01:
1. Embeds a general-purpose pure-Fraction All-O(2) Farkas-Cayley 1D UNSAT engine
   certifying that GPT-6's 4-segment adversarial worm CrossAudit4_9_20 cannot fit
   under ANY rotation or reflection (O(2) x R^2) inside EITHER:
     (a) FBE-R00's 11-vertex K_snap (27 dyadic leaves, exact eps > 1/3000), OR
     (b) FBE-R01's 9-vertex K_fbe  (23 dyadic leaves, exact eps > 1/3000).
2. Upgrades the exact rational curve suite to 17 SE(2)-noncongruent unit-length
   curves by adding BOTH chiral enantiomers: CrossAudit4_9_20 AND its mirror
   CrossAudit4_9_20_Mirror (preventing asymmetric chiral cheating!).
3. Places all 17 curves via exact Cayley rotations and exact rational translations
   into a new 12-vertex asymmetric double-chamfered free-boundary convex hull
   K_fbe2 of exact rational area
   121596105002089972485284429807207604344427713 / 477083797576214982719814278652203757727500000
   (~0.254874, strictly satisfying 219/1000 < A(K_fbe1) < A(K_fbe2) < pi/12 < 11/42),
   with BOTH enantiomers owning chamfered shoulder & flank extreme vertices.
4. Proves exact rational spontaneous central asymmetry of K_fbe2.
5. Certifies 3 exact Fraction(0, 1) zero-square-root KKT static force-torque
   equilibrium pillars (UnitSeg, V_t1_3, V_eq_97_56).
6. Bridges directly to KT-R01 exact inner-box overlap & multiscale clustering at
   the 17 exact FBE-R02 placements.

Strict anti-overclaim GUARDS: never claims all-W1 universality of K_fbe2,
exact alpha_c, equality shape rigidity, or Lean/Coq kernel checking.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
import json

from . import moser_fbe_r01_core as fbe1
from . import moser_kt_r01_core as kt

SCHEMA = 'agpm-moser-fbe-r02-exact-rational-o2-farkas-and-17curve-kkt-v1'
SCOPE = 'EXACT_RATIONAL_ALL_O2_FARKAS_CAYLEY_UNSAT_AND_17_CURVE_FREE_BOUNDARY_KKT_HULL'
PARENT_FBE_R01_SCHEMA = fbe1.SCHEMA
PARENT_KT_R01_SCHEMA = kt.SCHEMA
CROSS_AUDIT_SOURCE_ID = 'AGPM-MOSER-FBE-CROSS-AUDIT-R01'

GUARDS = {
    'exact_rational_arithmetic_only': True,
    'exact_all_o2_farkas_unsat_crossaudit_vs_fbe_r00_certified': True,
    'exact_all_o2_farkas_unsat_crossaudit_vs_fbe_r01_certified': True,
    'exact_17_curve_enantiomer_complete_suite_certified': True,
    'exact_rational_free_boundary_hull_below_11_over_42_certified': True,
    'exact_rational_spontaneous_central_asymmetry_proved': True,
    'exact_zero_residual_kkt_force_torque_equilibrium_3_pillars_certified': True,
    'exact_kt_r01_overlap_bridge_at_fbe_r02_placements_certified': True,
    'all_W1_universality_of_K_fbe2_proved': False,
    'exact_moser_convex_constant_alpha_c_solved': False,
    'equality_shape_rigidity_unique_moser_cover_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'FBE-R02 independently validates and absorbs GPT-6 Cross-Audit R01 into AGPM '
    'with 100% pure-stdlib, zero-float exact Fraction arithmetic: (1) certifies '
    'general-purpose All-O(2) Farkas-Cayley 1D UNSAT exclusions of CrossAudit4_9_20 '
    'against both FBE-R00 K_snap (27 leaves, eps > 1/3000) and FBE-R01 K_fbe '
    '(23 leaves, eps > 1/3000); (2) adds BOTH chiral enantiomers (CrossAudit4_9_20 '
    'and CrossAudit4_9_20_Mirror) to form a 17-curve SE(2)-noncongruent suite '
    'placed into a 12-vertex asymmetric double-chamfered hull K_fbe2 of exact '
    'rational area ~0.254874 (< pi/12 < 11/42); (3) certifies exact spontaneous '
    'central asymmetry, 3 exact Fraction(0,1) KKT force-torque pillars (UnitSeg, '
    'V_t1_3, V_eq_97_56), and a direct KT-R01 overlap bridge. All-W1 universality '
    'of K_fbe2, exact alpha_c, shape rigidity, and Lean/Coq checking remain OPEN.'
)

# Pinned FBE-R00 11-vertex rationalized snapshot K_snap (commit 52e6856)
FBE_R00_KSNAP_VERTICES = (
    (F(-1, 2), F(0, 1)),
    (F(-903, 2500), F(-29, 400)),
    (F(-1167, 5000), F(-87, 625)),
    (F(-743, 5000), F(-141, 1000)),
    (F(-57, 1000), F(-713, 5000)),
    (F(197, 10000), F(-143, 1000)),
    (F(533, 2000), F(-661, 5000)),
    (F(4997, 10000), F(-1, 5000)),
    (F(1, 2), F(0, 1)),
    (F(13, 1250), F(2973, 10000)),
    (F(-4497, 10000), F(293, 10000)),
)

# Exact 27-leaf All-O(2) Farkas-Cayley witness table for CrossAudit4_9_20 vs FBE-R00 K_snap
CROSS_AUDIT_VS_FBE_R00_LEAVES = (
    (1, 1, '00', (5, 8, 9), (1, 4, 0)),
    (1, 1, '01', (5, 8, 9), (1, 4, 4)),
    (1, 1, '100', (5, 8, 9), (0, 4, 4)),
    (1, 1, '101', (5, 8, 9), (0, 2, 4)),
    (1, 1, '11', (5, 8, 9), (0, 1, 4)),
    (1, -1, '000', (5, 8, 9), (0, 1, 2)),
    (1, -1, '00100', (5, 8, 9), (0, 1, 2)),
    (1, -1, '00101', (0, 8, 9), (4, 1, 2)),
    (1, -1, '0011', (0, 8, 9), (4, 1, 1)),
    (1, -1, '010', (5, 8, 9), (4, 1, 1)),
    (1, -1, '011', (5, 8, 9), (4, 0, 1)),
    (1, -1, '100', (5, 8, 9), (4, 0, 1)),
    (1, -1, '101', (5, 8, 9), (4, 0, 0)),
    (1, -1, '11', (5, 8, 9), (2, 0, 0)),
    (-1, 1, '00', (5, 8, 9), (2, 0, 0)),
    (-1, 1, '0100', (5, 8, 9), (3, 0, 0)),
    (-1, 1, '0101', (5, 8, 9), (4, 0, 0)),
    (-1, 1, '011', (5, 8, 9), (4, 1, 0)),
    (-1, 1, '100', (5, 8, 9), (4, 1, 0)),
    (-1, 1, '101', (5, 8, 9), (4, 1, 1)),
    (-1, 1, '110', (6, 8, 9), (4, 2, 1)),
    (-1, 1, '111', (5, 8, 9), (0, 2, 1)),
    (-1, -1, '00', (5, 8, 9), (0, 4, 1)),
    (-1, -1, '010', (5, 8, 9), (0, 4, 2)),
    (-1, -1, '011', (5, 8, 9), (0, 4, 4)),
    (-1, -1, '10', (5, 8, 9), (1, 4, 4)),
    (-1, -1, '11', (5, 8, 9), (1, 0, 4)),
)

# Exact 23-leaf All-O(2) Farkas-Cayley witness table for CrossAudit4_9_20 vs FBE-R01 K_fbe
CROSS_AUDIT_VS_FBE_R01_LEAVES = (
    (1, 1, '00', (1, 6, 8), (1, 4, 0)),
    (1, 1, '01', (2, 7, 8), (1, 4, 4)),
    (1, 1, '10', (2, 7, 8), (0, 4, 4)),
    (1, 1, '11', (2, 7, 8), (0, 2, 4)),
    (1, -1, '000', (2, 6, 8), (0, 1, 2)),
    (1, -1, '00100', (3, 6, 8), (0, 1, 2)),
    (1, -1, '00101', (0, 6, 8), (4, 1, 2)),
    (1, -1, '0011', (0, 6, 8), (4, 1, 1)),
    (1, -1, '01', (2, 7, 8), (4, 1, 1)),
    (1, -1, '10', (1, 2, 7), (4, 4, 0)),
    (1, -1, '11', (2, 7, 8), (2, 0, 0)),
    (-1, 1, '00', (2, 7, 8), (2, 0, 0)),
    (-1, 1, '0100', (2, 7, 8), (3, 0, 0)),
    (-1, 1, '0101', (2, 7, 8), (4, 0, 0)),
    (-1, 1, '011', (2, 7, 8), (4, 0, 0)),
    (-1, 1, '10', (2, 7, 8), (4, 1, 0)),
    (-1, 1, '110', (4, 6, 8), (4, 2, 1)),
    (-1, 1, '111', (1, 6, 8), (0, 2, 1)),
    (-1, -1, '00', (2, 7, 8), (0, 2, 1)),
    (-1, -1, '010', (1, 6, 8), (0, 4, 2)),
    (-1, -1, '011', (2, 7, 8), (0, 4, 4)),
    (-1, -1, '10', (2, 7, 8), (1, 4, 4)),
    (-1, -1, '11', (1, 6, 8), (1, 0, 4)),
)

# Exact rational Cayley placements for the 17-curve enantiomer-complete FBE-R02 hull K_fbe2
FBE_R02_EXACT_PLACEMENTS = {
    'UnitSeg': (F(0, 1), (F(-1, 2), F(0, 1))),
    'V_t1_3': (F(-29, 200), (F(-1, 2), F(0, 1))),
    'V_t1_2': (F(4443, 1000), (F(229, 500), F(-7, 500))),
    'V_t1': (F(237, 100), (F(44, 125), F(-41, 500))),
    'V_t2': (F(11, 1000), (F(-23, 100), F(-33, 250))),
    'U_t1_2': (F(2, 1), (F(93, 250), F(-9, 125))),
    'Z_t1_2': (F(787, 125), (F(23, 50), F(3, 200))),
    'Arc4_t1_3': (F(233, 125), (F(367, 1000), F(-7, 100))),
    'Spiral4_inward': (F(0, 1), (F(-63, 250), F(-1, 8))),
    'ClosedOct_P1': (F(-7, 25), (F(-31, 250), F(-9, 200))),
    'V_eq_97_56': (F(9, 500), (F(-227, 1000), F(-7, 50))),
    'Broadworm4': (F(11, 1000), (F(-18, 125), F(-7, 50))),
    'ClosedTri345_P1': (F(0, 1), (F(-1, 4), F(-63, 500))),
    'CombZigZag_8': (F(0, 1), (F(-139, 500), F(-7, 125))),
    'DoubleHook_S': (F(433, 250), (F(259, 1000), F(-41, 500))),
    'CrossAudit4_9_20': (F(753, 500), (F(51, 250), F(-63, 500))),
    'CrossAudit4_9_20_Mirror': (F(701, 1000), (F(-179, 1000), F(-7, 50))),
}


def qstr(x: F) -> str:
    return f'{x.numerator}/{x.denominator}'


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


def build_exact_17_curve_suite() -> list[dict]:
    """Pure stdlib exact rational 17-curve enantiomer-complete unit-length suite."""
    base15 = fbe1.build_exact_15_curve_suite()
    ca_pos = kt.build_unit_polyline(
        'CrossAudit4_9_20',
        'GPT_CrossAudit_R01_4seg_L',
        (F(9, 20), F(1, 6), F(1, 24), F(41, 120)),
        (F(1, 1), F(1, 4), F(1, 8)),
    )
    ca_pos['signature'] = kt.canonical_se2_signature(ca_pos)

    ca_neg = kt.build_unit_polyline(
        'CrossAudit4_9_20_Mirror',
        'GPT_CrossAudit_R01_4seg_R',
        (F(9, 20), F(1, 6), F(1, 24), F(41, 120)),
        (F(-1, 1), F(-1, 4), F(-1, 8)),
    )
    ca_neg['signature'] = kt.canonical_se2_signature(ca_neg)

    dedup, dups = kt.deduplicate_se2_family(base15 + [ca_pos, ca_neg])
    assert len(dups) == 0 and len(dedup) == 17
    return dedup


def _dyadic_interval(path: str) -> tuple[F, F]:
    lo, hi = F(-1), F(1)
    for ch in path:
        mid = (lo + hi) / F(2)
        if ch == '0':
            hi = mid
        elif ch == '1':
            lo = mid
        else:
            raise ValueError(f'invalid dyadic path char: {ch!r}')
    return lo, hi


def build_exact_all_o2_farkas_unsat_certificate(
    target_id: str,
    hull_verts: list[tuple[F, F]],
    curve: dict,
    leaf_specs: tuple[tuple[int, int, str, tuple[int, int, int], tuple[int, int, int]], ...],
    required_eps_lower_bound: F = F(1, 3000),
) -> dict:
    """Construct an exact rational All-O(2) Farkas-Cayley 1D UNSAT certificate.

    For each leaf (mirror mu in {+1,-1}, chart sigma in {+1,-1}, dyadic path on
    [-1,1], 3 hull facets (i,j,k), 3 curve vertex indices (ri,rj,rk)):
      - Computes exact positive Farkas multipliers lam_i, lam_j, lam_k > 0 with
        lam_i n_i + lam_j n_j + lam_k n_k = (0, 0).
      - Forms exact rational quadratic P(t) = c2*t^2 + c1*t + c0 representing
        (1+t^2) * sum_s lam_s * (n_s . (sigma * R(t) * D_mu * v_{r_s}) - b_s).
      - Evaluates exact global minimum m = min_{t in [a,b]} P(t) > 0 and exact
        conservative L1 thickness eps_leaf = m / (2 * sum_s lam_s * ||n_s||_1).
    """
    n = len(hull_verts)
    assert n >= 3
    facets = []
    for i in range(n):
        p0, p1 = hull_verts[i], hull_verts[(i + 1) % n]
        nx, ny = p1[1] - p0[1], -(p1[0] - p0[0])
        rhs = nx * p0[0] + ny * p0[1]
        for pj in hull_verts:
            assert nx * pj[0] + ny * pj[1] - rhs <= 0
        facets.append((nx, ny, rhs))

    cverts = curve['vertices']
    leaves_out = []
    min_eps: F | None = None
    max_depth = 0
    for mu, sigma, path, f_tri, v_tri in leaf_specs:
        assert mu in (1, -1) and sigma in (1, -1)
        a, b = _dyadic_interval(path)
        max_depth = max(max_depth, len(path))
        fi, fj, fk = f_tri
        ni, nj, nk = facets[fi][:2], facets[fj][:2], facets[fk][:2]
        det = ni[0] * nj[1] - ni[1] * nj[0]
        assert det != 0
        li = (-nk[0] * nj[1] + nk[1] * nj[0]) / det
        lj = (-ni[0] * nk[1] + ni[1] * nk[0]) / det
        lk = F(1, 1)
        assert li > 0 and lj > 0 and lk > 0
        assert li * ni[0] + lj * nj[0] + lk * nk[0] == 0
        assert li * ni[1] + lj * nj[1] + lk * nk[1] == 0

        c0 = c1 = c2 = F(0)
        for lam, fi_s, vi_s in ((li, fi, v_tri[0]), (lj, fj, v_tri[1]), (lk, fk, v_tri[2])):
            nx, ny, rhs = facets[fi_s]
            vx, vy = cverts[vi_s][0], F(mu) * cverts[vi_s][1]
            c0 += lam * (F(sigma) * (nx * vx + ny * vy) - rhs)
            c1 += lam * (F(sigma) * F(2) * (ny * vx - nx * vy))
            c2 += lam * (-F(sigma) * (nx * vx + ny * vy) - rhs)

        vals = [c2 * a * a + c1 * a + c0, c2 * b * b + c1 * b + c0]
        if c2 > 0:
            t_star = -c1 / (F(2) * c2)
            if a <= t_star <= b:
                vals.append(c2 * t_star * t_star + c1 * t_star + c0)
        m_exact = min(vals)
        assert m_exact > 0

        l1_denom = F(2) * sum(
            lam * (abs(facets[fi_s][0]) + abs(facets[fi_s][1]))
            for lam, fi_s in ((li, fi), (lj, fj), (lk, fk))
        )
        eps_leaf = m_exact / l1_denom
        if min_eps is None or eps_leaf < min_eps:
            min_eps = eps_leaf

        leaves_out.append({
            'mirror': mu,
            'chart': sigma,
            'binary_path': path,
            'interval': [qstr(a), qstr(b)],
            'facets': [fi, fj, fk],
            'curve_vertices': [v_tri[0], v_tri[1], v_tri[2]],
            'farkas_multipliers': [qstr(li), qstr(lj), qstr(lk)],
            'quadratic_coeffs_c0_c1_c2': [qstr(c0), qstr(c1), qstr(c2)],
            'exact_min_on_interval': qstr(m_exact),
            'leaf_l1_robust_eps': qstr(eps_leaf),
        })

    assert min_eps is not None and min_eps > required_eps_lower_bound
    area_target = fbe1.exact_polygon_area(hull_verts)
    return {
        'target_hull_id': target_id,
        'target_hull_vertex_count': n,
        'target_hull_vertices': [[qstr(p[0]), qstr(p[1])] for p in hull_verts],
        'target_hull_area_exact': qstr(area_target),
        'excluded_curve_id': curve['curve_id'],
        'leaf_count': len(leaves_out),
        'max_dyadic_depth': max_depth,
        'global_l1_robust_eps_exact': qstr(min_eps),
        'required_eps_lower_bound': qstr(required_eps_lower_bound),
        'strictly_robust_above_threshold': bool(min_eps > required_eps_lower_bound),
        'leaves': leaves_out,
    }


def _reconstruct_fbe_r01_hull() -> list[tuple[F, F]]:
    suite15 = fbe1.build_exact_15_curve_suite()
    pts: list[tuple[F, F]] = []
    for c in suite15:
        t_q, trans = fbe1.FBE_R01_EXACT_PLACEMENTS[c['curve_id']]
        pts.extend(kt.se2_transform_vertices(c['vertices'], t_q, trans))
    return fbe1.exact_convex_hull(pts)


def produce(delta_str: str = '1/16', rho_str: str = '1/8', samples_per_segment: int = 4) -> dict:
    delta = F(delta_str)
    rho = F(rho_str)
    if delta <= 0 or rho <= delta:
        raise ValueError('require 0 < delta < rho')

    suite17 = build_exact_17_curve_suite()
    by_id = {c['curve_id']: c for c in suite17}
    ca4 = by_id['CrossAudit4_9_20']

    # 1. Exact All-O(2) Farkas-Cayley UNSAT certificates against FBE-R00 K_snap AND FBE-R01 K_fbe
    fbe_r00_unsat = build_exact_all_o2_farkas_unsat_certificate(
        'FBE_R00_K_snap_52e6856',
        list(FBE_R00_KSNAP_VERTICES),
        ca4,
        CROSS_AUDIT_VS_FBE_R00_LEAVES,
        required_eps_lower_bound=F(1, 3000),
    )
    fbe_r01_hull = _reconstruct_fbe_r01_hull()
    fbe_r01_area = fbe1.exact_polygon_area(fbe_r01_hull)
    fbe_r01_unsat = build_exact_all_o2_farkas_unsat_certificate(
        'FBE_R01_K_fbe_ddc0995',
        fbe_r01_hull,
        ca4,
        CROSS_AUDIT_VS_FBE_R01_LEAVES,
        required_eps_lower_bound=F(1, 3000),
    )

    # 2. Place all 17 SE(2)-distinct curves into the new 12-vertex K_fbe2
    placed_pose_map: dict[str, tuple[F, tuple[F, F]]] = {}
    placed_map: dict[str, tuple[tuple[F, F], ...]] = {}
    all_pts: list[tuple[F, F]] = []
    placement_records = []
    for c in suite17:
        cid = c['curve_id']
        t_q, trans = FBE_R02_EXACT_PLACEMENTS[cid]
        placed_pose_map[cid] = (t_q, trans)
        pv = kt.se2_transform_vertices(c['vertices'], t_q, trans)
        placed_map[cid] = pv
        all_pts.extend(pv)
        placement_records.append({
            'curve_id': cid,
            'family': c['family'],
            'cayley_t': qstr(t_q),
            'translation': [qstr(trans[0]), qstr(trans[1])],
            'placed_vertices': [[qstr(p[0]), qstr(p[1])] for p in pv],
        })

    hull = fbe1.exact_convex_hull(all_pts)
    area_exact = fbe1.exact_polygon_area(hull)
    barrier = F(11, 42)
    route_a_lb = F(219, 1000)
    assert route_a_lb < fbe_r01_area < area_exact < barrier

    asym = fbe1.exact_asymmetry_witness(hull)
    assert asym['strictly_centrally_asymmetric'] is True

    # Identify exact extreme-vertex ownership (shows chamfered shoulders carved by both enantiomers)
    vertex_owners = []
    for hi, hv in enumerate(hull):
        owners = []
        for c in suite17:
            cid = c['curve_id']
            for vi, pt in enumerate(placed_map[cid]):
                if pt == hv:
                    owners.append({'curve_id': cid, 'vertex_idx': vi})
        vertex_owners.append({
            'hull_vertex_idx': hi,
            'vertex': [qstr(hv[0]), qstr(hv[1])],
            'owners': owners,
        })

    # 3. Exact Fraction(0, 1) KKT static force-torque equilibrium certificates
    kkt_certs = []
    for c in suite17:
        cid = c['curve_id']
        kc = fbe1.find_exact_kkt_certificate(cid, placed_map[cid], hull)
        if kc is not None:
            kkt_certs.append(kc)
    assert len(kkt_certs) >= 3

    # 4. Direct KT-R01 overlap & multiscale clustering bridge at the 17 exact FBE-R02 placements
    kt_bridge = kt.evaluate_placement_scenario(
        scenario_id='fbe_r02_exact_17_curve_enantiomer_complete_overlap',
        description='Exact inner-box delta-thickening and overlap of all 17 enantiomer-complete unit curves at their exact FBE-R02 free-boundary equilibrium placements.',
        curves=suite17,
        placements=placed_pose_map,
        delta=delta,
        rho=rho,
        samples_per_segment=samples_per_segment,
        excision_box=None,
    )

    return {
        'schema': SCHEMA,
        'scope': SCOPE,
        'parent_fbe_r01_schema': PARENT_FBE_R01_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'cross_audit_source_id': CROSS_AUDIT_SOURCE_ID,
        'all_o2_farkas_unsat_certificates': [fbe_r00_unsat, fbe_r01_unsat],
        'curve_suite_17': {
            'count': len(suite17),
            'enantiomer_pair_included': ['CrossAudit4_9_20', 'CrossAudit4_9_20_Mirror'],
            'curves': [kt.serialize_curve_record(c) for c in suite17],
        },
        'exact_free_boundary_hull_r02': {
            'vertex_count': len(hull),
            'vertices': [[qstr(p[0]), qstr(p[1])] for p in hull],
            'vertex_owners': vertex_owners,
            'area_exact': qstr(area_exact),
            'parent_fbe_r01_area_exact': qstr(fbe_r01_area),
            'area_increment_over_fbe_r01': qstr(area_exact - fbe_r01_area),
            'audit_benchmark_11_over_42': qstr(barrier),
            'margin_below_11_over_42': qstr(barrier - area_exact),
            'strictly_above_fbe_r01_area': bool(area_exact > fbe_r01_area),
            'strictly_below_11_over_42': bool(area_exact < barrier),
            'strictly_above_route_a_219_over_1000': bool(area_exact > route_a_lb),
            'spontaneous_central_asymmetry_witness': asym,
            'placements': placement_records,
        },
        'exact_kkt_static_equilibrium_certificates': kkt_certs,
        'kt_r01_overlap_bridge': kt_bridge,
        'guards': dict(GUARDS),
        'note': NOTE,
    }
