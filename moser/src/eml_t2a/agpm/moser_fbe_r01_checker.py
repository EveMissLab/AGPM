"""Independent pure-stdlib mathematical verifier for AGPM x Moser FBE-R01.

STRICT ISOLATION RULE:
- NEVER imports moser_fbe_r01_core, moser_fbe_r01_prover, or any other AGPM
  core/prover module.
- NEVER imports numpy, scipy, shapely, or matplotlib, and NEVER calls float().
- Independently verifies in 100% exact Fraction arithmetic:
  1. Schema, scope, and strict anti-overclaim GUARDS.
  2. All 15 unit-length curves (exact Cayley reconstruction, arc length == 1,
     segment Euclidean lengths, pairwise SE(2) non-congruence).
  3. Exact Cayley placement of all 15 curves, exact convex hull K_fbe, exact
     area (219/1000 < area < 11/42), and exact vertex containment in K_fbe.
  4. Exact spontaneous central-asymmetry witness (2*c - v* strictly outside K_fbe).
  5. Exact Fraction(0, 1) KKT static force-torque equilibrium certificates
     (edge incidence == 0, lambda > 0, sum(lambda) == 1, net force == (0,0),
     net torque == 0) on locked pillar curves.
  6. Direct KT-R01 inner-box delta-thickening, grid multiplicity, Cauchy-Schwarz
     lower bound, and multiscale rho-box clustering at the EXACT FBE-R01 placements!
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-fbe-r01-exact-rational-free-boundary-kkt-v1'
SCOPE = 'EXACT_RATIONAL_FREE_BOUNDARY_CONVEX_HULL_KKT_EQUILIBRIUM_AND_KT_R01_BRIDGE'
PARENT_KT_R01_SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'

REQUIRED_FALSE_GUARDS = (
    'all_W1_universality_of_K_fbe_proved',
    'exact_moser_convex_constant_alpha_c_solved',
    'equality_shape_rigidity_unique_moser_cover_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'exact_rational_arithmetic_only',
    'exact_15_curve_unit_length_suite_noncongruent_certified',
    'exact_rational_free_boundary_hull_below_11_over_42_certified',
    'exact_rational_spontaneous_central_asymmetry_proved',
    'exact_zero_residual_kkt_force_torque_equilibrium_certified',
    'exact_kt_r01_overlap_bridge_at_fbe_placements_certified',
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

        # 2. Verify all 15 unit-length curves & SE(2) non-congruence
        suite = cert['curve_suite_15']
        curves_raw = suite['curves']
        if not isinstance(curves_raw, list) or len(curves_raw) != suite['count'] or len(curves_raw) != 15:
            return CheckResult(False, 'REJECTED', 'expected exactly 15 curves')
        seen_sigs: set[tuple] = set()
        curve_map: dict[str, list[tuple[F, F]]] = {}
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
                    return CheckResult(False, 'REJECTED', f'curve {cid} segment {i} length mismatch')
            fwd_turns = tuple((_dot(dirs[i], dirs[i + 1]), _cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
            rev_lengths = tuple(reversed(lengths))
            rev_turns = tuple((c, -s) for c, s in reversed(fwd_turns))
            sig_key = min((lengths, fwd_turns), (rev_lengths, rev_turns))
            if sig_key in seen_sigs:
                return CheckResult(False, 'REJECTED', f'curve {cid} SE(2)-congruent duplicate')
            seen_sigs.add(sig_key)
            if _dist_sq(verts[0], verts[-1]) != _q(cr['signature']['endpoint_dist_sq']):
                return CheckResult(False, 'REJECTED', f'curve {cid} endpoint_dist_sq mismatch')
            curve_map[cid] = verts

        # 3. Verify exact rational Cayley placements, exact hull K_fbe, area < 11/42, and containment
        efh = cert['exact_free_boundary_hull']
        placements = efh['placements']
        if len(placements) != 15:
            return CheckResult(False, 'REJECTED', 'expected 15 placements in exact_free_boundary_hull')
        placed_pose: dict[str, tuple[F, tuple[F, F]]] = {}
        placed_verts: dict[str, list[tuple[F, F]]] = {}
        all_pts: list[tuple[F, F]] = []
        for pl in placements:
            cid = pl['curve_id']
            if cid not in curve_map or cid in placed_pose:
                return CheckResult(False, 'REJECTED', f'invalid or duplicate placement {cid}')
            t = _q(pl['cayley_t'])
            c_r, s_r = _cayley(t)
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            placed_pose[cid] = (t, (tx, ty))
            exp_pv = [(c_r * vx - s_r * vy + tx, s_r * vx + c_r * vy + ty) for vx, vy in curve_map[cid]]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pv:
                return CheckResult(False, 'REJECTED', f'placed_vertices mismatch for {cid}')
            placed_verts[cid] = exp_pv
            all_pts.extend(exp_pv)

        hull_exp = _hull(all_pts)
        claimed_hull = [(_q(p[0]), _q(p[1])) for p in efh['vertices']]
        if hull_exp != claimed_hull or len(hull_exp) != efh['vertex_count'] or len(hull_exp) < 3:
            return CheckResult(False, 'REJECTED', 'exact_free_boundary_hull vertices mismatch')
        nh = len(hull_exp)
        area_exp = sum(
            (hull_exp[i][0] * hull_exp[(i + 1) % nh][1] - hull_exp[i][1] * hull_exp[(i + 1) % nh][0] for i in range(nh)),
            F(0),
        ) / F(2)
        if (
            area_exp != _q(efh['area_exact'])
            or _q(efh['audit_benchmark_11_over_42']) != F(11, 42)
            or _q(efh['margin_below_11_over_42']) != F(11, 42) - area_exp
            or not (F(219, 1000) < area_exp < F(11, 42))
            or efh.get('strictly_below_11_over_42') is not True
            or efh.get('strictly_above_route_a_219_over_1000') is not True
        ):
            return CheckResult(False, 'REJECTED', 'exact_free_boundary_hull area bounds mismatch')
        for cid, p_v in placed_verts.items():
            for pt in p_v:
                for i in range(nh):
                    if _cross_o(hull_exp[i], hull_exp[(i + 1) % nh], pt) < 0:
                        return CheckResult(False, 'REJECTED', f'placed curve {cid} escapes hull at edge {i}')

        # 4. Verify exact spontaneous central-asymmetry witness
        aw = efh['spontaneous_central_asymmetry_witness']
        cx_exp = sum((v[0] for v in hull_exp), F(0)) / F(nh)
        cy_exp = sum((v[1] for v in hull_exp), F(0)) / F(nh)
        if [_q(aw['vertex_centroid'][0]), _q(aw['vertex_centroid'][1])] != [cx_exp, cy_exp]:
            return CheckResult(False, 'REJECTED', 'asymmetry vertex_centroid mismatch')
        wi = int(aw['witness_hull_vertex_idx'])
        ei = int(aw['violated_hull_edge_idx'])
        if not (0 <= wi < nh and 0 <= ei < nh):
            return CheckResult(False, 'REJECTED', 'asymmetry witness index out of range')
        wv = hull_exp[wi]
        ref_exp = (F(2) * cx_exp - wv[0], F(2) * cy_exp - wv[1])
        cval_exp = _cross_o(hull_exp[ei], hull_exp[(ei + 1) % nh], ref_exp)
        if (
            [_q(aw['witness_hull_vertex'][0]), _q(aw['witness_hull_vertex'][1])] != [wv[0], wv[1]]
            or [_q(aw['reflected_point_2c_minus_v'][0]), _q(aw['reflected_point_2c_minus_v'][1])] != [ref_exp[0], ref_exp[1]]
            or _q(aw['strict_negative_cross']) != cval_exp
            or not (cval_exp < 0)
            or aw.get('strictly_centrally_asymmetric') is not True
        ):
            return CheckResult(False, 'REJECTED', 'spontaneous central-asymmetry witness failed')

        # 5. Verify exact Fraction(0, 1) KKT static force-torque equilibrium certificates
        kkt_list = cert['exact_kkt_static_equilibrium_certificates']
        if not isinstance(kkt_list, list) or len(kkt_list) < 2:
            return CheckResult(False, 'REJECTED', 'expected at least 2 exact KKT equilibrium certificates')
        seen_kkt: set[str] = set()
        for kc in kkt_list:
            cid = kc['curve_id']
            if cid not in placed_verts or cid in seen_kkt:
                return CheckResult(False, 'REJECTED', f'invalid or duplicate KKT curve {cid}')
            seen_kkt.add(cid)
            contacts = kc['contacts']
            if len(contacts) != kc['active_pair_count'] or len(contacts) < 2:
                return CheckResult(False, 'REJECTED', f'invalid KKT contact count for {cid}')
            fx = fy = ft = lam_sum = F(0)
            seen_v: set[int] = set()
            seen_pairs: set[tuple[int, int]] = set()
            for ct in contacts:
                vi = int(ct['vertex_idx'])
                he = int(ct['hull_edge_idx'])
                if not (0 <= vi < len(placed_verts[cid]) and 0 <= he < nh) or (vi, he) in seen_pairs:
                    return CheckResult(False, 'REJECTED', f'invalid or duplicate KKT (v,e) pair for {cid}')
                seen_pairs.add((vi, he))
                seen_v.add(vi)
                p = placed_verts[cid][vi]
                h0, h1 = hull_exp[he], hull_exp[(he + 1) % nh]
                if _cross_o(h0, h1, p) != 0:
                    return CheckResult(False, 'REJECTED', f'KKT contact vertex {vi} not on hull edge {he} for {cid}')
                nx_exp, ny_exp = h1[1] - h0[1], -(h1[0] - h0[0])
                tau_exp = p[0] * ny_exp - p[1] * nx_exp
                if (
                    [_q(ct['outward_normal_unnorm'][0]), _q(ct['outward_normal_unnorm'][1])] != [nx_exp, ny_exp]
                    or _q(ct['torque']) != tau_exp
                ):
                    return CheckResult(False, 'REJECTED', f'KKT normal/torque mismatch for {cid}')
                lam = _q(ct['multiplier_lambda'])
                if lam <= 0:
                    return CheckResult(False, 'REJECTED', f'KKT multiplier not strictly positive for {cid}')
                lam_sum += lam
                fx += lam * nx_exp
                fy += lam * ny_exp
                ft += lam * tau_exp
            if (
                len(seen_v) != kc['contact_vertex_count']
                or lam_sum != F(1)
                or fx != F(0)
                or fy != F(0)
                or ft != F(0)
                or kc['exact_net_force'] != ['0/1', '0/1']
                or kc['exact_net_torque'] != '0/1'
                or kc['sum_multipliers'] != '1/1'
            ):
                return CheckResult(False, 'REJECTED', f'KKT exact zero force-torque balance failed for {cid}')

        # 6. Verify KT-R01 overlap bridge at the EXACT FBE-R01 placements
        bridge = cert['kt_r01_overlap_bridge']
        delta = _q(bridge['delta'])
        h_sc = _q(bridge['half_side'])
        if delta <= 0 or h_sc <= 0 or F(2) * h_sc * h_sc > delta * delta:
            return CheckResult(False, 'REJECTED', 'bridge violates 2*h^2 <= delta^2')
        if len(bridge['placements']) != 15:
            return CheckResult(False, 'REJECTED', 'bridge placement count mismatch')
        curve_rects: list[list[tuple[F, F, F, F]]] = []
        bridge_cids: list[str] = []
        for pl in bridge['placements']:
            cid = pl['curve_id']
            if cid not in placed_pose:
                return CheckResult(False, 'REJECTED', f'unknown curve {cid} in bridge')
            bridge_cids.append(cid)
            t = _q(pl['cayley_t'])
            tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
            if (t, (tx, ty)) != placed_pose[cid]:
                return CheckResult(False, 'REJECTED', f'bridge placement diverges from FBE-R01 placement for {cid}')
            exp_pv = placed_verts[cid]
            if [(_q(p[0]), _q(p[1])) for p in pl['placed_vertices']] != exp_pv:
                return CheckResult(False, 'REJECTED', f'bridge vertices mismatch for {cid}')
            if len(pl['inner_boxes']) != pl['inner_box_count'] or len(pl['inner_boxes']) < 1:
                return CheckResult(False, 'REJECTED', f'bridge inner_box_count mismatch for {cid}')
            rects: list[tuple[F, F, F, F]] = []
            for b in pl['inner_boxes']:
                si = int(b['seg_idx'])
                alpha = _q(b['alpha'])
                if not (0 <= si < len(exp_pv) - 1) or not (F(0) <= alpha <= F(1)):
                    return CheckResult(False, 'REJECTED', f'bridge box not on segment for {cid}')
                p0, p1 = exp_pv[si], exp_pv[si + 1]
                exp_cx = p0[0] + alpha * (p1[0] - p0[0])
                exp_cy = p0[1] + alpha * (p1[1] - p0[1])
                cx_b, cy_b = _q(b['center'][0]), _q(b['center'][1])
                if (cx_b, cy_b) != (exp_cx, exp_cy):
                    return CheckResult(False, 'REJECTED', f'bridge box center mismatch for {cid}')
                bh = _q(b['half_side'])
                if bh <= 0 or F(2) * bh * bh > delta * delta:
                    return CheckResult(False, 'REJECTED', f'bridge box Euclidean bound violated for {cid}')
                rect = tuple(_q(x) for x in b['rect'])
                if rect != (cx_b - bh, cy_b - bh, cx_b + bh, cy_b + bh):
                    return CheckResult(False, 'REJECTED', f'bridge box rect mismatch for {cid}')
                rects.append(rect)
            curve_rects.append(rects)
        if len(set(bridge_cids)) != 15:
            return CheckResult(False, 'REJECTED', 'duplicate curve in bridge')

        m_br = _grid_multiplicity(curve_rects)
        oc = bridge['overlap_certificate']
        u_c, s_c, e_c, q_c, p_c, cs_c = (
            _q(oc['union_area']), _q(oc['sum_areas']), _q(oc['double_counted_excess']),
            _q(oc['second_moment']), _q(oc['sum_pair_intersections']), _q(oc['cs_lower_bound']),
        )
        if (u_c, s_c, e_c, q_c, p_c) != (m_br['union'], m_br['mass'], m_br['excess'], m_br['second'], m_br['pair_sum']):
            return CheckResult(False, 'REJECTED', 'bridge multiplicity mismatch')
        if s_c - e_c != u_c or q_c != s_c + F(2) * p_c or u_c * q_c < s_c * s_c or (s_c * s_c / q_c) != cs_c:
            return CheckResult(False, 'REJECTED', 'bridge CS / inclusion-exclusion mismatch')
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
            return CheckResult(False, 'REJECTED', 'bridge multiscale clustering mismatch')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_FBE_R01',
            (
                f'verified 15 SE(2)-distinct unit curves, exact {nh}-vertex asymmetric '
                f'free-boundary hull (area={efh["area_exact"]} < 11/42), '
                f'{len(kkt_list)} exact Fraction(0,1) KKT force-torque equilibrium certs, '
                f'and KT-R01 overlap bridge'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
