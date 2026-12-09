"""Independent mathematical verifier for AGPM x Moser x Kakeya Transfer (KT-R01).

STRICT ISOLATION RULE:
This module NEVER imports moser_kt_r01_core or moser_kt_r01_prover.
It independently re-checks all exact rational arithmetic, Cayley orthogonality,
unit arc lengths, SE(2) non-congruence, Euclidean inner-box containment
(2*h^2 <= delta^2), multiplicity / second-moment / Cauchy-Schwarz identities,
apex-excised weighted Cauchy-Schwarz bounds, multiscale rho-box clustering,
SE(2)-universal endpoint separation, and anti-overclaim GUARDS.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'
SCOPE = 'EXACT_RATIONAL_KAKEYA_MOSER_TRANSFER_AND_MULTISCALE_OVERLAP_ENGINE'

REQUIRED_FALSE_GUARDS = (
    'universal_all_se2_n_overlap_bound_kt_r00_7_proved',
    'new_unconditional_moser_area_lower_bound_kt_r00_8_proved',
    'moser_optimum_shape_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'r00_exact_identities_verified',
    'exact_rational_arithmetic_only',
    'non_congruent_se2_family_certified',
    'inner_box_euclidean_containment_certified',
    'se2_universal_endpoint_separation_certified',
    'unweighted_cs_tangency_bush_obstruction_certified',
    'apex_excised_weighted_cs_verified_on_tested_configs',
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


def _sqrt_gap_gt(d1_sq: F, d2_sq: F, gap: F) -> bool:
    if gap < 0 or d1_sq < 0 or d2_sq < 0:
        return False
    a, b = (d1_sq, d2_sq) if d1_sq >= d2_sq else (d2_sq, d1_sq)
    if gap == 0:
        return a > b
    lhs = a - b - gap * gap
    return lhs > 0 and lhs * lhs > F(4) * gap * gap * b


def _grid_multiplicity(
    curve_rects: list[list[tuple[F, F, F, F]]],
    excision_box: tuple[F, F, F, F] | None = None,
) -> dict:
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
    if excision_box is not None:
        ex0, ey0, ex1, ey1 = excision_box
        if ex1 <= ex0 or ey1 <= ey0:
            raise ValueError('degenerate excision box')
        xs_set.add(ex0)
        xs_set.add(ex1)
        ys_set.add(ey0)
        ys_set.add(ey1)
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
    hist: dict[int, F] = {}
    ex_union = ex_mass = ex_excess = ex_second = F(0)
    ex_ix0 = xi[excision_box[0]] if excision_box else -1
    ex_ix1 = xi[excision_box[2]] if excision_box else -1
    ex_iy0 = yi[excision_box[1]] if excision_box else -1
    ex_iy1 = yi[excision_box[3]] if excision_box else -1

    for ix in range(nx):
        wx = xs[ix + 1] - xs[ix]
        in_x = excision_box is not None and (ex_ix0 <= ix < ex_ix1)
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
            hist[m] = hist.get(m, F(0)) + dA
            tmp = mask
            while tmp:
                lsb = tmp & -tmp
                curve_areas[lsb.bit_length() - 1] += dA
                tmp ^= lsb
            if excision_box is not None and not (in_x and ex_iy0 <= iy < ex_iy1):
                ex_union += dA
                ex_mass += m * dA
                ex_excess += (m - 1) * dA
                ex_second += (m * m) * dA

    return {
        'union': union,
        'mass': mass,
        'excess': excess,
        'second': second,
        'pair_sum': pair_sum,
        'curve_areas': curve_areas,
        'hist': hist,
        'ex_union': ex_union,
        'ex_mass': ex_mass,
        'ex_excess': ex_excess,
        'ex_second': ex_second,
    }


def verify(cert: dict) -> CheckResult:
    try:
        if not isinstance(cert, dict):
            return CheckResult(False, 'REJECTED', 'certificate must be a JSON object')
        if cert.get('schema') != SCHEMA or cert.get('scope') != SCOPE:
            return CheckResult(False, 'REJECTED', 'schema or scope mismatch')

        # 1. Anti-overclaim guards check
        guards = cert.get('guards')
        if not isinstance(guards, dict):
            return CheckResult(False, 'REJECTED', 'missing guards')
        for k in REQUIRED_FALSE_GUARDS:
            if guards.get(k) is not False:
                return CheckResult(False, 'REJECTED', f'guard {k} promoted to non-false')
        for k in REQUIRED_TRUE_GUARDS:
            if guards.get(k) is not True:
                return CheckResult(False, 'REJECTED', f'guard {k} is not true')

        # 2. Verify R00 baseline identities
        r00 = cert['r00_baseline']
        for piv in r00['kt_r00_1_pivot_radii']:
            a = _q(piv['a'])
            L = _q(piv['L'])
            rad = _q(piv['radius'])
            if rad != max(a, L - a) or _q(piv['radius_sq']) != rad * rad:
                return CheckResult(False, 'REJECTED', 'KT-R00.1 pivot radius mismatch')

        r3 = r00['kt_r00_2_three_rectangles']
        r3_rects = [[tuple(_q(x) for x in r)] for r in r3['rectangles']]
        m3 = _grid_multiplicity(r3_rects)
        if (
            m3['union'] != _q(r3['union_area'])
            or m3['mass'] != _q(r3['sum_areas'])
            or m3['excess'] != _q(r3['double_counted_excess'])
            or m3['second'] != _q(r3['second_moment'])
            or m3['pair_sum'] != _q(r3['sum_pair_intersections'])
            or m3['union'] != F(15, 16)
            or m3['mass'] != F(11, 8)
            or m3['second'] != F(5, 2)
            or (m3['mass'] ** 2 / m3['second']) != _q(r3['cs_lower_bound'])
        ):
            return CheckResult(False, 'REJECTED', 'KT-R00.2 3-rectangle identity mismatch')

        prev_u = None
        for row in r00['kt_r00_4_free_rotation_collapse']:
            u = _q(row['union_area'])
            n_c = int(row['n_copies'])
            if _q(row['mass']) != n_c * u or _q(row['second_moment']) != (n_c * n_c) * u:
                return CheckResult(False, 'REJECTED', 'KT-R00.4 free-rotation collapse identity failed')
            if _q(row['cs_lower_bound']) != u:
                return CheckResult(False, 'REJECTED', 'KT-R00.4 CS collapse mismatch')
            if prev_u is not None and not (u < prev_u):
                return CheckResult(False, 'REJECTED', 'KT-R00.4 collapse area not strictly shrinking with delta')
            prev_u = u

        # 3. Verify KT-R00.6 exact Cayley unit-length family & SE(2) non-congruence
        fam = cert['family']
        curves_raw = fam['curves']
        if not isinstance(curves_raw, list) or len(curves_raw) != fam['unique_count'] or len(curves_raw) < 2:
            return CheckResult(False, 'REJECTED', 'invalid curve family count')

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
                    return CheckResult(False, 'REJECTED', f'curve {cid} segment {i} Euclidean length mismatch')

            fwd_turns = tuple((_dot(dirs[i], dirs[i + 1]), _cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
            rev_lengths = tuple(reversed(lengths))
            rev_turns = tuple((c, -s) for c, s in reversed(fwd_turns))
            sig_key = min((lengths, fwd_turns), (rev_lengths, rev_turns))
            if sig_key in seen_sigs:
                return CheckResult(False, 'REJECTED', f'curve {cid} is SE(2)-congruent to another family member')
            seen_sigs.add(sig_key)

            ep_sq = _dist_sq(verts[0], verts[-1])
            if ep_sq != _q(cr['signature']['endpoint_dist_sq']):
                return CheckResult(False, 'REJECTED', f'curve {cid} endpoint_dist_sq mismatch')
            curve_map[cid] = {'verts': verts, 'ep_sq': ep_sq}

        # 4. Verify SE(2)-universal endpoint separation certificate
        sep = cert['se2_universal_endpoint_separation']
        sep_delta = _q(sep['delta'])
        sep_gap = _q(sep['gap_2delta'])
        if sep_gap != F(2) * sep_delta:
            return CheckResult(False, 'REJECTED', 'endpoint separation gap != 2*delta')
        if sep['separated_count'] != len(sep['separated_pairs']):
            return CheckResult(False, 'REJECTED', 'separated_count mismatch')
        for sp in sep['separated_pairs']:
            c1, c2 = sp['pair']
            d1_sq = curve_map[c1]['ep_sq']
            d2_sq = curve_map[c2]['ep_sq']
            if d1_sq != _q(sp['d1_sq']) or d2_sq != _q(sp['d2_sq']):
                return CheckResult(False, 'REJECTED', f'endpoint dist mismatch for {c1},{c2}')
            if not _sqrt_gap_gt(d1_sq, d2_sq, sep_gap):
                return CheckResult(False, 'REJECTED', f'false endpoint separation claim for {c1},{c2}')

        # 5. Verify every placement scenario (inner boxes, exact multiplicity, weighted CS, multiscale rho)
        scenarios = cert['scenarios']
        if not isinstance(scenarios, list) or len(scenarios) < 1:
            return CheckResult(False, 'REJECTED', 'no scenarios present')
        for sc in scenarios:
            delta = _q(sc['delta'])
            h_sc = _q(sc['half_side'])
            if delta <= 0 or h_sc <= 0 or F(2) * h_sc * h_sc > delta * delta:
                return CheckResult(False, 'REJECTED', f'scenario {sc["scenario_id"]} violates 2*h^2 <= delta^2')

            curve_rects: list[list[tuple[F, F, F, F]]] = []
            cids: list[str] = []
            for pl in sc['placements']:
                cid = pl['curve_id']
                cids.append(cid)
                t = _q(pl['cayley_t'])
                c_rot, s_rot = _cayley(t)
                tx, ty = _q(pl['translation'][0]), _q(pl['translation'][1])
                expected_pverts = [
                    (c_rot * vx - s_rot * vy + tx, s_rot * vx + c_rot * vy + ty)
                    for vx, vy in curve_map[cid]['verts']
                ]
                claimed_pverts = [(_q(v[0]), _q(v[1])) for v in pl['placed_vertices']]
                if expected_pverts != claimed_pverts:
                    return CheckResult(False, 'REJECTED', f'SE(2) placement mismatch for {cid} in {sc["scenario_id"]}')

                rects: list[tuple[F, F, F, F]] = []
                if len(pl['inner_boxes']) != pl['inner_box_count'] or len(pl['inner_boxes']) < 1:
                    return CheckResult(False, 'REJECTED', f'inner_box_count mismatch for {cid}')
                for b in pl['inner_boxes']:
                    si = int(b['seg_idx'])
                    alpha = _q(b['alpha'])
                    if not (0 <= si < len(expected_pverts) - 1) or not (F(0) <= alpha <= F(1)):
                        return CheckResult(False, 'REJECTED', f'box center not on segment for {cid}')
                    p0, p1 = expected_pverts[si], expected_pverts[si + 1]
                    exp_cx = p0[0] + alpha * (p1[0] - p0[0])
                    exp_cy = p0[1] + alpha * (p1[1] - p0[1])
                    cx, cy = _q(b['center'][0]), _q(b['center'][1])
                    if (cx, cy) != (exp_cx, exp_cy):
                        return CheckResult(False, 'REJECTED', f'box center mismatch for {cid}')
                    bh = _q(b['half_side'])
                    if bh <= 0 or F(2) * bh * bh > delta * delta:
                        return CheckResult(False, 'REJECTED', f'box half_side violates Euclidean containment for {cid}')
                    rect = tuple(_q(x) for x in b['rect'])
                    if rect != (cx - bh, cy - bh, cx + bh, cy + bh):
                        return CheckResult(False, 'REJECTED', f'box rect corners mismatch for {cid}')
                    rects.append(rect)
                curve_rects.append(rects)

            ex_block = sc['apex_excised_weighted_cs']
            ex_box = tuple(_q(x) for x in ex_block['excision_box']) if ex_block is not None else None
            m = _grid_multiplicity(curve_rects, excision_box=ex_box)

            oc = sc['overlap_certificate']
            u_c = _q(oc['union_area'])
            s_c = _q(oc['sum_areas'])
            e_c = _q(oc['double_counted_excess'])
            q_c = _q(oc['second_moment'])
            p_c = _q(oc['sum_pair_intersections'])
            cs_c = _q(oc['cs_lower_bound'])
            if (u_c, s_c, e_c, q_c, p_c) != (m['union'], m['mass'], m['excess'], m['second'], m['pair_sum']):
                return CheckResult(False, 'REJECTED', f'overlap identity mismatch in {sc["scenario_id"]}')
            if s_c - e_c != u_c or q_c != s_c + F(2) * p_c or u_c * q_c < s_c * s_c:
                return CheckResult(False, 'REJECTED', f'Cauchy-Schwarz / inclusion-exclusion failed in {sc["scenario_id"]}')
            if (s_c * s_c / q_c if q_c > 0 else F(0)) != cs_c:
                return CheckResult(False, 'REJECTED', f'cs_lower_bound mismatch in {sc["scenario_id"]}')
            for cid, ca in zip(cids, m['curve_areas']):
                if _q(oc['curve_areas'][cid]) != ca:
                    return CheckResult(False, 'REJECTED', f'curve area mismatch for {cid}')

            if ex_block is not None:
                eu = _q(ex_block['union_area'])
                es = _q(ex_block['sum_areas'])
                ee = _q(ex_block['double_counted_excess'])
                eq = _q(ex_block['second_moment'])
                ecs = _q(ex_block['cs_lower_bound'])
                if (eu, es, ee, eq) != (m['ex_union'], m['ex_mass'], m['ex_excess'], m['ex_second']):
                    return CheckResult(False, 'REJECTED', f'excised overlap mismatch in {sc["scenario_id"]}')
                if eu > u_c or eu * eq < es * es:
                    return CheckResult(False, 'REJECTED', f'excised monotonicity/CS failed in {sc["scenario_id"]}')
                if (es * es / eq if eq > 0 else F(0)) != ecs:
                    return CheckResult(False, 'REJECTED', f'excised cs_lower_bound mismatch in {sc["scenario_id"]}')

            # Verify multiscale rho box clustering independently
            ms = sc['multiscale_clustering']
            rho = _q(ms['rho'])
            if rho <= delta:
                return CheckResult(False, 'REJECTED', f'multiscale requires rho > delta in {sc["scenario_id"]}')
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
                return CheckResult(False, 'REJECTED', f'multiscale rho clustering mismatch in {sc["scenario_id"]}')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_KT_R01',
            f'verified {len(curves_raw)} SE(2)-distinct unit curves, {len(scenarios)} scenarios, R00 baseline, and anti-overclaim guards',
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
