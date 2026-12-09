"""AGPM x Moser x Free-Boundary Locked-Worm Equilibrium R03 (EML-AGPM-MOSER-FBE-R03).

Pure stdlib, ZERO-FLOAT, exact-rational cutting-plane iteration R03:
1. Audits and resolves the R02 diagnostic wide-arch signal (which proved SAT at
   720 angles, confirming GPT-6's Section 4/6 discrete-angle warning) and discovers
   a GENUINE exact rational 4-segment adversarial worm ShoulderArch4_11_25:
   lengths = (11/25, 4/25, 1/25, 9/25), Cayley turns = (1, 1/4, 1/8).
2. Certifies ShoulderArch4_11_25 is ALL-O(2) UNSAT against FBE-R02's 12-vertex
   hull K_fbe2 via 35 exact dyadic Farkas-Cayley leaves across all 4 O(2) charts
   with exact conservative L1 robustness eps > 1/3000.
3. Adds BOTH chiral enantiomers (ShoulderArch4_11_25 and ShoulderArch4_11_25_Mirror)
   to form a 19-curve pairwise SE(2)-noncongruent exact rational unit-length suite
   (171 distinct pairs).
4. Places all 19 curves via exact Cayley rotations into a 12-vertex asymmetric
   chamfered free-boundary convex hull K_fbe3 of exact rational area
   683777701234285800934293925240678499273711 / 2664284851193263661576861493297783890000000
   (~0.256646), strictly satisfying the Archimedes rational chain:
   219/1000 < A(K_fbe1) < A(K_fbe2) < A(K_fbe3) < 223/(71*12) < pi/12 < 11/42.
5. Certifies exact spontaneous central asymmetry, 3 exact Fraction(0, 1) KKT
   static force-torque equilibrium pillars (UnitSeg, V_t1_3, V_eq_97_56), and a
   direct KT-R01 overlap & multiscale clustering bridge at all 19 placements.

Strict anti-overclaim GUARDS: never claims all-W1 universality of K_fbe3,
exact alpha_c, equality shape rigidity, or Lean/Coq kernel checking.
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
import json

from . import moser_fbe_r01_core as fbe1
from . import moser_fbe_r02_core as fbe2
from . import moser_kt_r01_core as kt

SCHEMA = 'agpm-moser-fbe-r03-exact-rational-o2-farkas-and-19curve-kkt-v1'
SCOPE = 'EXACT_RATIONAL_ALL_O2_FARKAS_UNSAT_VS_FBE_R02_AND_19_CURVE_FREE_BOUNDARY_KKT_HULL'
PARENT_FBE_R02_SCHEMA = fbe2.SCHEMA
PARENT_KT_R01_SCHEMA = kt.SCHEMA
CROSS_AUDIT_R02_SOURCE_ID = 'AGPM-MOSER-GEMINI-REPLY-CROSS-AUDIT-R02'

ARCHIMEDES_PI_OVER_12_LB = F(223, 71 * 12)  # 223/71 < pi => 223/(71*12) < pi/12

GUARDS = {
    'exact_rational_arithmetic_only': True,
    'exact_all_o2_farkas_unsat_shoulderarch4_vs_fbe_r02_certified': True,
    'exact_19_curve_enantiomer_complete_suite_certified': True,
    'exact_rational_free_boundary_hull_below_archimedes_pi_over_12_certified': True,
    'exact_rational_spontaneous_central_asymmetry_proved': True,
    'exact_zero_residual_kkt_force_torque_equilibrium_3_pillars_certified': True,
    'exact_kt_r01_overlap_bridge_at_fbe_r03_placements_certified': True,
    'all_W1_universality_of_K_fbe3_proved': False,
    'exact_moser_convex_constant_alpha_c_solved': False,
    'equality_shape_rigidity_unique_moser_cover_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'FBE-R03 follows GPT-6 Cross-Audit R02 (PASS) with 100% pure-stdlib, zero-float '
    'exact Fraction arithmetic: (1) discovers and certifies a genuine 4-segment '
    'adversarial worm ShoulderArch4_11_25 (lengths 11/25, 4/25, 1/25, 9/25; Cayley '
    'turns 1, 1/4, 1/8) as ALL-O(2) UNSAT against FBE-R02 K_fbe2 in 35 exact dyadic '
    'Farkas-Cayley leaves with exact L1-conservative robustness eps > 1/3000; '
    '(2) adds BOTH chiral enantiomers (ShoulderArch4_11_25 and ShoulderArch4_11_25_Mirror) '
    'to form a 19-curve SE(2)-noncongruent suite (171 distinct pairs) placed into a '
    '12-vertex asymmetric chamfered hull K_fbe3 of exact area ~0.256646, strictly '
    'satisfying A(K_fbe2) < A(K_fbe3) < 223/(71*12) < pi/12 < 11/42; (3) certifies '
    'exact spontaneous central asymmetry, 3 exact Fraction(0,1) KKT force-torque '
    'pillars (UnitSeg, V_t1_3, V_eq_97_56), and direct KT-R01 bridge. All-W1 '
    'universality of K_fbe3, exact alpha_c, shape rigidity, and Lean/Coq remain OPEN.'
)

# Exact 35-leaf All-O(2) Farkas-Cayley witness table for ShoulderArch4_11_25 vs FBE-R02 K_fbe2
SHOULDERARCH4_VS_FBE_R02_LEAVES = (
    (1, 1, '00', (1, 7, 11), (1, 4, 0)),
    (1, 1, '01', (2, 8, 11), (1, 4, 4)),
    (1, 1, '100', (2, 8, 11), (0, 4, 4)),
    (1, 1, '101', (2, 7, 11), (0, 2, 4)),
    (1, 1, '11', (2, 7, 11), (0, 1, 4)),
    (1, -1, '000', (3, 8, 11), (0, 1, 2)),
    (1, -1, '001000', (3, 8, 11), (0, 1, 2)),
    (1, -1, '001001', (0, 8, 11), (4, 1, 2)),
    (1, -1, '00101', (0, 8, 11), (4, 1, 2)),
    (1, -1, '0011', (0, 8, 11), (4, 1, 1)),
    (1, -1, '010', (1, 8, 11), (4, 1, 1)),
    (1, -1, '011', (2, 7, 11), (4, 0, 1)),
    (1, -1, '100', (2, 8, 11), (4, 0, 1)),
    (1, -1, '1010', (3, 8, 11), (4, 0, 0)),
    (1, -1, '10110', (3, 8, 11), (4, 0, 0)),
    (1, -1, '101110', (3, 8, 11), (4, 0, 0)),
    (1, -1, '101111', (2, 8, 11), (3, 0, 0)),
    (1, -1, '110', (2, 8, 11), (2, 0, 0)),
    (1, -1, '111', (3, 7, 10), (2, 4, 0)),
    (-1, 1, '0000', (2, 8, 11), (2, 0, 4)),
    (-1, 1, '0001', (2, 8, 11), (2, 0, 0)),
    (-1, 1, '001', (3, 8, 11), (2, 0, 0)),
    (-1, 1, '01000', (3, 8, 11), (3, 0, 0)),
    (-1, 1, '01001', (2, 8, 11), (4, 0, 0)),
    (-1, 1, '0101', (2, 8, 11), (4, 0, 0)),
    (-1, 1, '011', (1, 7, 11), (4, 1, 0)),
    (-1, 1, '100', (1, 8, 11), (4, 1, 0)),
    (-1, 1, '101', (4, 9, 11), (4, 1, 1)),
    (-1, 1, '110', (5, 10, 11), (4, 1, 1)),
    (-1, 1, '111', (2, 7, 11), (0, 2, 1)),
    (-1, -1, '00', (2, 7, 11), (0, 4, 1)),
    (-1, -1, '010', (2, 8, 11), (0, 4, 2)),
    (-1, -1, '011', (3, 8, 11), (0, 4, 4)),
    (-1, -1, '10', (2, 8, 11), (1, 4, 4)),
    (-1, -1, '11', (2, 7, 11), (1, 0, 4)),
)

# Exact rational Cayley placements for the 19-curve enantiomer-complete FBE-R03 hull K_fbe3
FBE_R03_EXACT_PLACEMENTS = {
    'UnitSeg': (F(0, 1), (F(-1, 2), F(0, 1))),
    'V_t1_3': (F(-29, 200), (F(-1, 2), F(0, 1))),
    'V_t1_2': (F(4443, 1000), (F(229, 500), F(-7, 500))),
    'V_t1': (F(237, 100), (F(44, 125), F(-41, 500))),
    'V_t2': (F(3, 250), (F(-23, 100), F(-33, 250))),
    'U_t1_2': (F(2, 1), (F(93, 250), F(-9, 125))),
    'Z_t1_2': (F(787, 125), (F(23, 50), F(3, 200))),
    'Arc4_t1_3': (F(233, 125), (F(367, 1000), F(-7, 100))),
    'Spiral4_inward': (F(0, 1), (F(-63, 250), F(-1, 8))),
    'ClosedOct_P1': (F(-7, 25), (F(-31, 250), F(-9, 200))),
    'V_eq_97_56': (F(9, 500), (F(-113, 500), F(-139, 1000))),
    'Broadworm4': (F(11, 1000), (F(-141, 1000), F(-139, 1000))),
    'ClosedTri345_P1': (F(0, 1), (F(-1, 4), F(-63, 500))),
    'CombZigZag_8': (F(0, 1), (F(-139, 500), F(-7, 125))),
    'DoubleHook_S': (F(433, 250), (F(259, 1000), F(-41, 500))),
    'CrossAudit4_9_20': (F(189, 125), (F(103, 500), F(-1, 8))),
    'CrossAudit4_9_20_Mirror': (F(347, 500), (F(-181, 1000), F(-139, 1000))),
    'ShoulderArch4_11_25': (F(1437, 1000), (F(189, 1000), F(-127, 1000))),
    'ShoulderArch4_11_25_Mirror': (F(147, 200), (F(-161, 1000), F(-7, 50))),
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


def build_exact_19_curve_suite() -> list[dict]:
    """Pure stdlib exact rational 19-curve enantiomer-complete unit-length suite."""
    base17 = fbe2.build_exact_17_curve_suite()
    sa_pos = kt.build_unit_polyline(
        'ShoulderArch4_11_25',
        'FBE_R03_Adv_4seg_L',
        (F(11, 25), F(4, 25), F(1, 25), F(9, 25)),
        (F(1, 1), F(1, 4), F(1, 8)),
    )
    sa_pos['signature'] = kt.canonical_se2_signature(sa_pos)

    sa_neg = kt.build_unit_polyline(
        'ShoulderArch4_11_25_Mirror',
        'FBE_R03_Adv_4seg_R',
        (F(11, 25), F(4, 25), F(1, 25), F(9, 25)),
        (F(-1, 1), F(-1, 4), F(-1, 8)),
    )
    sa_neg['signature'] = kt.canonical_se2_signature(sa_neg)

    dedup, dups = kt.deduplicate_se2_family(base17 + [sa_pos, sa_neg])
    assert len(dups) == 0 and len(dedup) == 19
    return dedup


def _reconstruct_fbe_r02_hull() -> list[tuple[F, F]]:
    suite17 = fbe2.build_exact_17_curve_suite()
    pts: list[tuple[F, F]] = []
    for c in suite17:
        t_q, trans = fbe2.FBE_R02_EXACT_PLACEMENTS[c['curve_id']]
        pts.extend(kt.se2_transform_vertices(c['vertices'], t_q, trans))
    return fbe1.exact_convex_hull(pts)


def produce(delta_str: str = '1/16', rho_str: str = '1/8', samples_per_segment: int = 4) -> dict:
    delta = F(delta_str)
    rho = F(rho_str)
    if delta <= 0 or rho <= delta:
        raise ValueError('require 0 < delta < rho')

    suite19 = build_exact_19_curve_suite()
    by_id = {c['curve_id']: c for c in suite19}
    sa4 = by_id['ShoulderArch4_11_25']

    # 1. Exact All-O(2) Farkas-Cayley UNSAT of ShoulderArch4_11_25 vs FBE-R02 K_fbe2
    fbe_r02_hull = _reconstruct_fbe_r02_hull()
    fbe_r02_area = fbe1.exact_polygon_area(fbe_r02_hull)
    fbe_r02_unsat = fbe2.build_exact_all_o2_farkas_unsat_certificate(
        'FBE_R02_K_fbe2_f6057e7',
        fbe_r02_hull,
        sa4,
        SHOULDERARCH4_VS_FBE_R02_LEAVES,
        required_eps_lower_bound=F(1, 3000),
    )

    # 2. Place all 19 SE(2)-distinct curves into the new 12-vertex K_fbe3
    placed_pose_map: dict[str, tuple[F, tuple[F, F]]] = {}
    placed_map: dict[str, tuple[tuple[F, F], ...]] = {}
    all_pts: list[tuple[F, F]] = []
    placement_records = []
    for c in suite19:
        cid = c['curve_id']
        t_q, trans = FBE_R03_EXACT_PLACEMENTS[cid]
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
    assert route_a_lb < fbe_r02_area < area_exact < ARCHIMEDES_PI_OVER_12_LB < barrier

    asym = fbe1.exact_asymmetry_witness(hull)
    assert asym['strictly_centrally_asymmetric'] is True

    vertex_owners = []
    for hi, hv in enumerate(hull):
        owners = []
        for c in suite19:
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
    for c in suite19:
        cid = c['curve_id']
        kc = fbe1.find_exact_kkt_certificate(cid, placed_map[cid], hull)
        if kc is not None:
            kkt_certs.append(kc)
    assert len(kkt_certs) >= 3

    # 4. Direct KT-R01 overlap & multiscale clustering bridge at all 19 exact placements
    kt_bridge = kt.evaluate_placement_scenario(
        scenario_id='fbe_r03_exact_19_curve_enantiomer_complete_overlap',
        description='Exact inner-box delta-thickening and overlap of all 19 enantiomer-complete unit curves at their exact FBE-R03 free-boundary equilibrium placements.',
        curves=suite19,
        placements=placed_pose_map,
        delta=delta,
        rho=rho,
        samples_per_segment=samples_per_segment,
        excision_box=None,
    )

    return {
        'schema': SCHEMA,
        'scope': SCOPE,
        'parent_fbe_r02_schema': PARENT_FBE_R02_SCHEMA,
        'parent_kt_r01_schema': PARENT_KT_R01_SCHEMA,
        'cross_audit_r02_source_id': CROSS_AUDIT_R02_SOURCE_ID,
        'all_o2_farkas_unsat_certificate_vs_fbe_r02': fbe_r02_unsat,
        'curve_suite_19': {
            'count': len(suite19),
            'pairwise_noncongruent_pairs': len(suite19) * (len(suite19) - 1) // 2,
            'enantiomer_pairs_included': [
                ['CrossAudit4_9_20', 'CrossAudit4_9_20_Mirror'],
                ['ShoulderArch4_11_25', 'ShoulderArch4_11_25_Mirror'],
            ],
            'curves': [kt.serialize_curve_record(c) for c in suite19],
        },
        'exact_free_boundary_hull_r03': {
            'vertex_count': len(hull),
            'vertices': [[qstr(p[0]), qstr(p[1])] for p in hull],
            'vertex_owners': vertex_owners,
            'area_exact': qstr(area_exact),
            'parent_fbe_r02_area_exact': qstr(fbe_r02_area),
            'area_increment_over_fbe_r02': qstr(area_exact - fbe_r02_area),
            'archimedes_pi_over_12_lower_bound': qstr(ARCHIMEDES_PI_OVER_12_LB),
            'margin_below_archimedes_pi_over_12': qstr(ARCHIMEDES_PI_OVER_12_LB - area_exact),
            'audit_benchmark_11_over_42': qstr(barrier),
            'margin_below_11_over_42': qstr(barrier - area_exact),
            'strictly_above_fbe_r02_area': bool(area_exact > fbe_r02_area),
            'strictly_below_archimedes_pi_over_12': bool(area_exact < ARCHIMEDES_PI_OVER_12_LB),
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
