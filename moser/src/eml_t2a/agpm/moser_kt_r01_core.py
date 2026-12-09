"""AGPM x Moser x Kakeya Transfer (KT-R01) untrusted proposal & certificate engine.

Pure Python stdlib + exact rational arithmetic (fractions.Fraction). No floats,
no external packages, no I/O in core algorithms. Every emitted certificate MUST
be independently re-verified by moser_kt_r01_checker (which never imports this
module).

Mathematical scope (faithful to EML-AGPM-MOSER-KT-R00):
- KT-R00.1..KT-R00.5: Exact rational verification of fixed-pivot sweep radii,
  3-rectangle overlap/second-moment identities, free-rotation collapse, and
  conditional uniform-family transfer schema.
- KT-R00.6: Exact Cayley unit-length polyline family generator (V, U, Z, 4-arc,
  inward spiral) with exact SE(2)-invariant canonicalization and deduplication.
- KT-R01.A/B: Exact SE(2)-universal endpoint/distance-spectrum separation
  certificates (pure rational, zero square roots).
- KT-R01.C: Exact inner-box Euclidean delta-thickening (2*h^2 <= delta^2),
  exact rational multiplicity / second-moment / pairwise-overlap sweep,
  multiscale (delta < rho < 1) clustering profile, adversarial placement search
  (arm-aligned fan & centroid-clustered), and unweighted vs. apex-excised
  weighted Cauchy-Schwarz comparison.
- Explicitly DOES NOT claim KT-R00.7 (universal all-SE(2)^N uniform overlap
  bound), KT-R00.8 (new unconditional Moser constant), or KT-R00.9 (Lean).
"""
from __future__ import annotations

from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json

SCHEMA = 'agpm-moser-kt-r01-kakeya-transfer-v1'
SCOPE = 'EXACT_RATIONAL_KAKEYA_MOSER_TRANSFER_AND_MULTISCALE_OVERLAP_ENGINE'
PARENT_W20_COMMIT_PREFIX = '74c5257'

GUARDS = {
    'r00_exact_identities_verified': True,
    'exact_rational_arithmetic_only': True,
    'non_congruent_se2_family_certified': True,
    'inner_box_euclidean_containment_certified': True,
    'se2_universal_endpoint_separation_certified': True,
    'unweighted_cs_tangency_bush_obstruction_certified': True,
    'apex_excised_weighted_cs_verified_on_tested_configs': True,
    'universal_all_se2_n_overlap_bound_kt_r00_7_proved': False,
    'new_unconditional_moser_area_lower_bound_kt_r00_8_proved': False,
    'moser_optimum_shape_proved': False,
    'lean_coq_checked': False,
}

NOTE = (
    'KT-R01 implements the R00 Section 8 Moser-Kakeya reverse-certificate '
    'pipeline in pure exact rational arithmetic: exact Cayley unit-length '
    'polylines (exact Euclidean arc length 1), SE(2)-invariant shape '
    'canonicalization and deduplication (KT-R00.6), exact Euclidean inner-box '
    'delta-thickening (2*h^2 <= delta^2), exact rational sweep-line union / '
    'multiplicity / second-moment / pairwise-overlap identities, multiscale '
    '(delta < rho < 1) clustering profiles, exact SE(2)-universal endpoint '
    'separation lemmas, and unweighted vs. apex-excised weighted Cauchy-Schwarz '
    'diagnostics on adversarial placements. Universal non-clustering over ALL '
    'independent SE(2)^N placements (KT-R00.7), unconditional positive Moser '
    'area bounds (KT-R00.8), and Lean formalization (KT-R00.9) remain OPEN.'
)

# Exact rational unit directions for support-width invariants:
# (1,0), (0,1), (3/5,4/5), (-4/5,3/5)
SUPPORT_DIRS = (
    (F(1), F(0)),
    (F(0), F(1)),
    (F(3, 5), F(4, 5)),
    (F(-4, 5), F(3, 5)),
)

R00_RECTS = (
    (F(0), F(0), F(1), F(1, 2)),
    (F(1, 2), F(0), F(3, 2), F(1, 2)),
    (F(1, 2), F(1, 4), F(5, 4), F(3, 4)),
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
    if not isinstance(s, str) or '/' not in s:
        raise ValueError(f'expected rational string a/b, got {s!r}')
    num_s, den_s = s.split('/', 1)
    return F(int(num_s), int(den_s))


def exact_cayley(t: F) -> tuple[F, F]:
    """Exact rational unit vector (c, s) on S^1 from Cayley parameter t."""
    denom = F(1) + t * t
    return (F(1) - t * t) / denom, (F(2) * t) / denom


def rot_mul(u: tuple[F, F], v: tuple[F, F]) -> tuple[F, F]:
    """Complex multiplication of two unit vectors (adds angles exactly)."""
    return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])


def dot(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[0] + a[1] * b[1]


def cross(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[1] - a[1] * b[0]


def dist_sq(a: tuple[F, F], b: tuple[F, F]) -> F:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def build_unit_polyline(
    curve_id: str,
    family: str,
    lengths: tuple[F, ...],
    turn_params: tuple[F, ...],
) -> dict:
    """Build an exact rational unit-length polyline from segment lengths & Cayley turns.

    Segment 0 starts at (0,0) along direction u_0 = (1,0).
    Each turn_params[j] rotates direction u_j by exact_cayley(turn_params[j])
    to produce u_{j+1}. Every segment has exact Euclidean length lengths[j],
    and sum(lengths) MUST equal 1.
    """
    if len(lengths) < 1:
        raise ValueError('polyline must have at least 1 segment')
    if len(turn_params) != len(lengths) - 1:
        raise ValueError('turn_params must have length len(lengths) - 1')
    if any(l <= 0 for l in lengths):
        raise ValueError('all segment lengths must be positive')
    if sum(lengths, F(0)) != F(1):
        raise ValueError('total Euclidean arc length must equal 1')

    dirs: list[tuple[F, F]] = [(F(1), F(0))]
    for t in turn_params:
        step = exact_cayley(t)
        dirs.append(rot_mul(dirs[-1], step))

    verts: list[tuple[F, F]] = [(F(0), F(0))]
    for l, u in zip(lengths, dirs):
        prev = verts[-1]
        verts.append((prev[0] + l * u[0], prev[1] + l * u[1]))

    return {
        'curve_id': curve_id,
        'family': family,
        'lengths': tuple(lengths),
        'turn_params': tuple(turn_params),
        'directions': tuple(dirs),
        'vertices': tuple(verts),
    }


def se2_transform_point(
    p: tuple[F, F],
    cayley_t: F,
    translation: tuple[F, F],
) -> tuple[F, F]:
    c, s = exact_cayley(cayley_t)
    return (c * p[0] - s * p[1] + translation[0], s * p[0] + c * p[1] + translation[1])


def se2_transform_vertices(
    verts: tuple[tuple[F, F], ...],
    cayley_t: F,
    translation: tuple[F, F],
) -> tuple[tuple[F, F], ...]:
    return tuple(se2_transform_point(p, cayley_t, translation) for p in verts)


def convex_hull_area(points: tuple[tuple[F, F], ...]) -> F:
    """Exact rational area of the convex hull of points (Andrew monotone chain)."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return F(0)

    def ccw(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list[tuple[F, F]] = []
    for p in pts:
        while len(lower) >= 2 and ccw(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[F, F]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and ccw(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    if len(hull) < 3:
        return F(0)
    twice = sum(
        (hull[i][0] * hull[(i + 1) % len(hull)][1] - hull[i][1] * hull[(i + 1) % len(hull)][0]
         for i in range(len(hull))),
        F(0),
    )
    return abs(twice) / F(2)


def canonical_se2_signature(curve: dict) -> dict:
    """Exact SE(2)-invariant canonical signature of an unoriented unit polyline.

    Under proper rigid motions SE(2) (no reflection), an unoriented polyline can
    be traversed forward or backward. Reversing traversal reverses segment order
    and negates the signed cross product (left turn becomes right turn when walked
    backward along the exact same point set). Taking min(forward, backward) gives
    a complete exact SE(2) congruence invariant for non-degenerate polylines.
    """
    lengths: tuple[F, ...] = curve['lengths']
    dirs: tuple[tuple[F, F], ...] = curve['directions']
    verts: tuple[tuple[F, F], ...] = curve['vertices']

    fwd_turns = tuple((dot(dirs[i], dirs[i + 1]), cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
    rev_lengths = tuple(reversed(lengths))
    rev_turns = tuple((c, -s) for c, s in reversed(fwd_turns))

    fwd_key = (lengths, fwd_turns)
    rev_key = (rev_lengths, rev_turns)
    canon_lengths, canon_turns = min(fwd_key, rev_key)

    pair_dists = tuple(
        sorted(dist_sq(verts[i], verts[j]) for i in range(len(verts)) for j in range(i + 1, len(verts)))
    )
    ep_sq = dist_sq(verts[0], verts[-1])
    diam_sq = pair_dists[-1] if pair_dists else F(0)
    ch_area = convex_hull_area(verts)
    widths = tuple(
        max(dot(v, d) for v in verts) - min(dot(v, d) for v in verts)
        for d in SUPPORT_DIRS
    )

    return {
        'canon_lengths': canon_lengths,
        'canon_turns': canon_turns,
        'endpoint_dist_sq': ep_sq,
        'diameter_sq': diam_sq,
        'pairwise_dist_sq_spectrum': pair_dists,
        'convex_hull_area': ch_area,
        'support_widths_4dir': widths,
    }


def deduplicate_se2_family(curves: list[dict]) -> tuple[list[dict], list[dict]]:
    """Deduplicate curves up to exact SE(2) unoriented congruence."""
    seen: dict[tuple, str] = {}
    unique: list[dict] = []
    duplicates: list[dict] = []
    for c in curves:
        sig = canonical_se2_signature(c)
        key = (sig['canon_lengths'], sig['canon_turns'])
        if key in seen:
            duplicates.append({'curve_id': c['curve_id'], 'congruent_to': seen[key]})
        else:
            seen[key] = c['curve_id']
            entry = dict(c)
            entry['signature'] = sig
            unique.append(entry)
    return unique, duplicates


def rational_sqrt_gap_exceeds(d1_sq: F, d2_sq: F, gap: F) -> bool:
    """Exact rational proof of |sqrt(d1_sq) - sqrt(d2_sq)| > gap, without floats.

    For a >= b >= 0 and g > 0:
      sqrt(a) - sqrt(b) > g
      <=> a - b - g^2 > 2*g*sqrt(b)
      <=> (a - b - g^2 > 0) and (a - b - g^2)^2 > 4*g^2*b.
    """
    if gap < 0:
        raise ValueError('gap must be nonnegative')
    a, b = (d1_sq, d2_sq) if d1_sq >= d2_sq else (d2_sq, d1_sq)
    if gap == 0:
        return a > b
    lhs = a - b - gap * gap
    if lhs <= 0:
        return False
    return lhs * lhs > F(4) * gap * gap * b


def certified_endpoint_separation(curves: list[dict], delta: F) -> dict:
    """Certify exact SE(2)-universal endpoint separation (KT-R01.B).

    If |d(v0, vk; gamma_i) - d(v0, vk; gamma_j)| > 2*delta, then under NO
    rigid motions g_i, g_j in SE(2) can both endpoints of g_i(gamma_i) lie
    within Euclidean distance delta of the corresponding endpoints of g_j(gamma_j).
    """
    gap = F(2) * delta
    total_pairs = 0
    separated_pairs: list[dict] = []
    unseparated_pairs: list[list[str]] = []
    for ci, cj in combinations(curves, 2):
        total_pairs += 1
        d1_sq = ci['signature']['endpoint_dist_sq']
        d2_sq = cj['signature']['endpoint_dist_sq']
        if rational_sqrt_gap_exceeds(d1_sq, d2_sq, gap):
            separated_pairs.append({
                'pair': [ci['curve_id'], cj['curve_id']],
                'd1_sq': fstr(d1_sq),
                'd2_sq': fstr(d2_sq),
                'gap': fstr(gap),
            })
        else:
            unseparated_pairs.append([ci['curve_id'], cj['curve_id']])
    return {
        'delta': fstr(delta),
        'gap_2delta': fstr(gap),
        'total_pairs': total_pairs,
        'separated_count': len(separated_pairs),
        'separated_pairs': separated_pairs,
        'unseparated_pairs': unseparated_pairs,
    }


def certified_inner_half_side(delta: F) -> F:
    """Largest simple dyadic/rational half-side h with exact 2*h^2 <= delta^2.

    Uses h = (7/10)*delta since 2*(7/10)^2 = 98/100 < 1, guaranteeing
    Euclidean distance from center to any corner of [x-h,x+h]x[y-h,y+h]
    is sqrt(2)*h = sqrt(98/100)*delta < delta.
    """
    if delta <= 0:
        raise ValueError('delta must be positive')
    h = F(7, 10) * delta
    assert F(2) * h * h <= delta * delta
    return h


def inner_boxes_for_placed_polyline(
    placed_verts: tuple[tuple[F, F], ...],
    delta: F,
    samples_per_segment: int = 4,
) -> list[dict]:
    """Generate certified inner squares strictly contained in N_delta(placed_polyline).

    Each square has center p = (1 - alpha)*v_j + alpha*v_{j+1} on segment j
    and half-side h = (7/10)*delta so 2*h^2 <= delta^2.
    """
    if samples_per_segment < 1:
        raise ValueError('samples_per_segment must be >= 1')
    h = certified_inner_half_side(delta)
    boxes: list[dict] = []
    seen_centers: set[tuple[F, F]] = set()
    for seg_idx in range(len(placed_verts) - 1):
        p0 = placed_verts[seg_idx]
        p1 = placed_verts[seg_idx + 1]
        for k in range(samples_per_segment + 1):
            alpha = F(k, samples_per_segment)
            cx = p0[0] + alpha * (p1[0] - p0[0])
            cy = p0[1] + alpha * (p1[1] - p0[1])
            if (cx, cy) in seen_centers:
                continue
            seen_centers.add((cx, cy))
            boxes.append({
                'seg_idx': seg_idx,
                'alpha': alpha,
                'center': (cx, cy),
                'half_side': h,
                'rect': (cx - h, cy - h, cx + h, cy + h),
            })
    return boxes


def exact_curve_family_multiplicity(
    curve_box_sets: list[list[tuple[F, F, F, F]]],
    excision_box: tuple[F, F, F, F] | None = None,
) -> dict:
    """Exact rational multiplicity, union, pairwise overlap, and CS bounds.

    Each curve i has rectilinear inner set E_i = union of curve_box_sets[i].
    Multiplicity m(x) counts DISTINCT curves i with x in E_i (never double-
    counting overlapping boxes within the same curve).

    If excision_box = (ex0, ey0, ex1, ey1) is provided, also computes the exact
    weighted/excised quantities on the complement of excision_box:
      |U| >= |U_w| >= S_w^2 / Q_w.
    """
    n_curves = len(curve_box_sets)
    xs_set: set[F] = set()
    ys_set: set[F] = set()
    for rects in curve_box_sets:
        for x0, y0, x1, y1 in rects:
            if x1 <= x0 or y1 <= y0:
                raise ValueError('degenerate rectangle')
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
    if len(xs) < 2 or len(ys) < 2:
        return {
            'union': F(0),
            'mass': F(0),
            'excess': F(0),
            'second': F(0),
            'pair_sum': F(0),
            'curve_areas': [F(0)] * n_curves,
            'histogram': {},
            'cs_lower_bound': F(0),
            'excised': None,
        }

    # Index x-strips and y-strips for fast exact lookup without O(cells * boxes) blowup
    x_index = {x: idx for idx, x in enumerate(xs)}
    y_index = {y: idx for idx, y in enumerate(ys)}
    nx = len(xs) - 1
    ny = len(ys) - 1

    # For each cell (ix, iy), store bitmask of covering curves
    cell_mask = [[0] * ny for _ in range(nx)]
    for ci, rects in enumerate(curve_box_sets):
        bit = 1 << ci
        for x0, y0, x1, y1 in rects:
            ix0, ix1 = x_index[x0], x_index[x1]
            iy0, iy1 = y_index[y0], y_index[y1]
            for ix in range(ix0, ix1):
                row = cell_mask[ix]
                for iy in range(iy0, iy1):
                    row[iy] |= bit

    dx = [xs[i + 1] - xs[i] for i in range(nx)]
    dy = [ys[j + 1] - ys[j] for j in range(ny)]

    union = F(0)
    mass = F(0)
    excess = F(0)
    second = F(0)
    pair_sum = F(0)
    curve_areas = [F(0)] * n_curves
    hist: dict[int, F] = {}

    # Excised region accumulators
    ex_union = F(0)
    ex_mass = F(0)
    ex_second = F(0)
    ex_excess = F(0)

    ex_ix0 = x_index[excision_box[0]] if excision_box is not None else -1
    ex_ix1 = x_index[excision_box[2]] if excision_box is not None else -1
    ex_iy0 = y_index[excision_box[1]] if excision_box is not None else -1
    ex_iy1 = y_index[excision_box[3]] if excision_box is not None else -1

    # Cache popcount and pair-count per distinct bitmask
    for ix in range(nx):
        row = cell_mask[ix]
        wx = dx[ix]
        in_ex_x = excision_box is not None and (ex_ix0 <= ix < ex_ix1)
        for iy in range(ny):
            mask = row[iy]
            if mask == 0:
                continue
            dA = wx * dy[iy]
            m = mask.bit_count()
            union += dA
            mass += m * dA
            excess += (m - 1) * dA
            second += (m * m) * dA
            if m >= 2:
                pair_sum += (m * (m - 1) // 2) * dA
            hist[m] = hist.get(m, F(0)) + dA

            # Update per-curve exact areas
            tmp = mask
            while tmp:
                lsb = tmp & -tmp
                ci = lsb.bit_length() - 1
                curve_areas[ci] += dA
                tmp ^= lsb

            if excision_box is not None:
                in_ex = in_ex_x and (ex_iy0 <= iy < ex_iy1)
                if not in_ex:
                    ex_union += dA
                    ex_mass += m * dA
                    ex_excess += (m - 1) * dA
                    ex_second += (m * m) * dA

    assert mass == sum(curve_areas, F(0))
    assert mass - excess == union
    assert second == mass + F(2) * pair_sum
    assert union * second >= mass * mass

    cs = (mass * mass / second) if second > 0 else F(0)
    excised_info = None
    if excision_box is not None:
        assert ex_mass - ex_excess == ex_union
        assert ex_union <= union
        assert ex_union * ex_second >= ex_mass * ex_mass
        ex_cs = (ex_mass * ex_mass / ex_second) if ex_second > 0 else F(0)
        excised_info = {
            'excision_box': [fstr(c) for c in excision_box],
            'union': ex_union,
            'mass': ex_mass,
            'excess': ex_excess,
            'second': ex_second,
            'cs_lower_bound': ex_cs,
        }

    return {
        'union': union,
        'mass': mass,
        'excess': excess,
        'second': second,
        'pair_sum': pair_sum,
        'curve_areas': curve_areas,
        'histogram': hist,
        'cs_lower_bound': cs,
        'excised': excised_info,
    }


def multiscale_box_clustering(
    curve_ids: list[str],
    curve_box_sets: list[list[tuple[F, F, F, F]]],
    rho: F,
) -> dict:
    """Coarse-scale rho box clustering diagnostic (R00 Section 8.3).

    Partitions occupied space into aligned rho x rho coarse boxes and reports
    for each occupied coarse box: which distinct curves enter it, coarse
    multiplicity m_rho(B), and peak/average clustering metrics.
    """
    if rho <= 0:
        raise ValueError('rho must be positive')
    box_curves: dict[tuple[int, int], set[int]] = {}
    for ci, rects in enumerate(curve_box_sets):
        for x0, y0, x1, y1 in rects:
            bx0 = int(x0 // rho)
            bx1 = int((x1 - F(1, 10**9)) // rho) if x1 > x0 else bx0
            by0 = int(y0 // rho)
            by1 = int((y1 - F(1, 10**9)) // rho) if y1 > y0 else by0
            for bx in range(bx0, bx1 + 1):
                for by in range(by0, by1 + 1):
                    # Exact box overlap check with [bx*rho, (bx+1)*rho] x [by*rho, (by+1)*rho]
                    rx0, rx1 = bx * rho, (bx + 1) * rho
                    ry0, ry1 = by * rho, (by + 1) * rho
                    if min(x1, rx1) > max(x0, rx0) and min(y1, ry1) > max(y0, ry0):
                        box_curves.setdefault((bx, by), set()).add(ci)

    occupied = len(box_curves)
    if occupied == 0:
        return {
            'rho': fstr(rho),
            'occupied_coarse_boxes': 0,
            'max_coarse_multiplicity': 0,
            'coarse_mass_sum': 0,
            'coarse_second_moment': 0,
            'coarse_area_upper_cover': '0/1',
            'heavily_clustered_boxes': [],
        }

    mults = [len(s) for s in box_curves.values()]
    max_m = max(mults)
    coarse_mass = sum(mults)
    coarse_second = sum(m * m for m in mults)
    heavy = [
        {
            'box_index': [bx, by],
            'multiplicity': len(s),
            'curves': [curve_ids[i] for i in sorted(s)],
        }
        for (bx, by), s in sorted(box_curves.items())
        if len(s) >= max(2, max_m - 1)
    ]
    return {
        'rho': fstr(rho),
        'occupied_coarse_boxes': occupied,
        'max_coarse_multiplicity': max_m,
        'coarse_mass_sum': coarse_mass,
        'coarse_second_moment': coarse_second,
        'coarse_area_upper_cover': fstr(F(occupied) * rho * rho),
        'heavily_clustered_boxes': heavy,
    }


def build_default_noncongruent_family() -> tuple[list[dict], list[dict]]:
    """Construct canonical non-congruent unit-length polyline family (KT-R00.6).

    Includes a deliberate reversed-V duplicate to verify SE(2) deduplication.
    """
    raw = [
        # 2-segment V-curves with distinct turning angles (all exact length 1)
        build_unit_polyline('V_t1_3', 'V_2seg', (F(1, 2), F(1, 2)), (F(1, 3),)),
        build_unit_polyline('V_t1_2', 'V_2seg', (F(1, 2), F(1, 2)), (F(1, 2),)),
        build_unit_polyline('V_t1', 'V_2seg', (F(1, 2), F(1, 2)), (F(1),)),
        build_unit_polyline('V_t2', 'V_2seg', (F(1, 2), F(1, 2)), (F(2),)),
        # Deliberate SE(2)-congruent duplicate of V_t1 (walked backward -> negative turn)
        build_unit_polyline('V_t1_rev_dup', 'V_2seg', (F(1, 2), F(1, 2)), (F(-1),)),
        # 3-segment U-curve & Z-curve (exact length 1)
        build_unit_polyline('U_t1_2', 'U_3seg', (F(1, 3), F(1, 3), F(1, 3)), (F(1, 2), F(1, 2))),
        build_unit_polyline('Z_t1_2', 'Z_3seg', (F(1, 3), F(1, 3), F(1, 3)), (F(1, 2), F(-1, 2))),
        # 4-segment polygonal arc & inward spiral (exact length 1)
        build_unit_polyline(
            'Arc4_t1_3',
            'Arc_4seg',
            (F(1, 4), F(1, 4), F(1, 4), F(1, 4)),
            (F(1, 3), F(1, 3), F(1, 3)),
        ),
        build_unit_polyline(
            'Spiral4_inward',
            'Spiral_4seg',
            (F(4, 10), F(3, 10), F(2, 10), F(1, 10)),
            (F(1), F(1), F(1)),
        ),
    ]
    return deduplicate_se2_family(raw)


def r00_baseline_block() -> dict:
    """Certify KT-R00.1, KT-R00.2, KT-R00.4 exact identities inside AGPM."""
    # KT-R00.1 pivot sweep radii for L=1
    pivots = [
        {'a': fstr(a), 'L': '1/1', 'radius': fstr(max(a, F(1) - a)), 'radius_sq': fstr(max(a, F(1) - a) ** 2)}
        for a in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1))
    ]
    # KT-R00.2 exact 3-rectangle overlap certificate
    m = exact_curve_family_multiplicity([[r] for r in R00_RECTS])
    # KT-R00.4 free-rotation collapse of 4 identical unit segments
    seg = build_unit_polyline('UnitSeg', 'Line_1seg', (F(1),), ())
    collapse_scales = []
    for delta in (F(1, 8), F(1, 16), F(1, 32)):
        boxes = inner_boxes_for_placed_polyline(seg['vertices'], delta, samples_per_segment=4)
        rects = [b['rect'] for b in boxes]
        cm = exact_curve_family_multiplicity([rects] * 4)
        collapse_scales.append({
            'delta': fstr(delta),
            'n_copies': 4,
            'union_area': fstr(cm['union']),
            'mass': fstr(cm['mass']),
            'second_moment': fstr(cm['second']),
            'cs_lower_bound': fstr(cm['cs_lower_bound']),
        })

    return {
        'kt_r00_1_pivot_radii': pivots,
        'kt_r00_2_three_rectangles': {
            'rectangles': [[fstr(c) for c in r] for r in R00_RECTS],
            'union_area': fstr(m['union']),
            'sum_areas': fstr(m['mass']),
            'double_counted_excess': fstr(m['excess']),
            'second_moment': fstr(m['second']),
            'sum_pair_intersections': fstr(m['pair_sum']),
            'cs_lower_bound': fstr(m['cs_lower_bound']),
            'multiplicity_histogram': {str(k): fstr(v) for k, v in sorted(m['histogram'].items())},
        },
        'kt_r00_4_free_rotation_collapse': collapse_scales,
    }


def serialize_curve_record(c: dict) -> dict:
    sig = c['signature']
    return {
        'curve_id': c['curve_id'],
        'family': c['family'],
        'lengths': [fstr(x) for x in c['lengths']],
        'turn_params': [fstr(x) for x in c['turn_params']],
        'vertices': [[fstr(v[0]), fstr(v[1])] for v in c['vertices']],
        'signature': {
            'canon_lengths': [fstr(x) for x in sig['canon_lengths']],
            'canon_turns': [[fstr(a), fstr(b)] for a, b in sig['canon_turns']],
            'endpoint_dist_sq': fstr(sig['endpoint_dist_sq']),
            'diameter_sq': fstr(sig['diameter_sq']),
            'pairwise_dist_sq_spectrum': [fstr(x) for x in sig['pairwise_dist_sq_spectrum']],
            'convex_hull_area': fstr(sig['convex_hull_area']),
            'support_widths_4dir': [fstr(x) for x in sig['support_widths_4dir']],
        },
    }


def evaluate_placement_scenario(
    scenario_id: str,
    description: str,
    curves: list[dict],
    placements: dict[str, tuple[F, tuple[F, F]]],
    delta: F,
    rho: F,
    samples_per_segment: int,
    excision_box: tuple[F, F, F, F] | None,
) -> dict:
    """Evaluate a complete exact SE(2) placement scenario at scales (delta, rho)."""
    placed_records = []
    curve_box_sets = []
    curve_ids = []
    for c in curves:
        cid = c['curve_id']
        t, trans = placements[cid]
        pverts = se2_transform_vertices(c['vertices'], t, trans)
        boxes = inner_boxes_for_placed_polyline(pverts, delta, samples_per_segment=samples_per_segment)
        rects = [b['rect'] for b in boxes]
        curve_ids.append(cid)
        curve_box_sets.append(rects)
        placed_records.append({
            'curve_id': cid,
            'cayley_t': fstr(t),
            'translation': [fstr(trans[0]), fstr(trans[1])],
            'placed_vertices': [[fstr(v[0]), fstr(v[1])] for v in pverts],
            'inner_box_count': len(boxes),
            'inner_boxes': [
                {
                    'seg_idx': b['seg_idx'],
                    'alpha': fstr(b['alpha']),
                    'center': [fstr(b['center'][0]), fstr(b['center'][1])],
                    'half_side': fstr(b['half_side']),
                    'rect': [fstr(x) for x in b['rect']],
                }
                for b in boxes
            ],
        })

    mult = exact_curve_family_multiplicity(curve_box_sets, excision_box=excision_box)
    ms = multiscale_box_clustering(curve_ids, curve_box_sets, rho)

    excised_out = None
    if mult['excised'] is not None:
        ex = mult['excised']
        excised_out = {
            'excision_box': ex['excision_box'],
            'union_area': fstr(ex['union']),
            'sum_areas': fstr(ex['mass']),
            'double_counted_excess': fstr(ex['excess']),
            'second_moment': fstr(ex['second']),
            'cs_lower_bound': fstr(ex['cs_lower_bound']),
            'cs_gain_ratio_over_unweighted': (
                fstr(ex['cs_lower_bound'] / mult['cs_lower_bound'])
                if mult['cs_lower_bound'] > 0
                else '0/1'
            ),
        }

    return {
        'scenario_id': scenario_id,
        'description': description,
        'delta': fstr(delta),
        'half_side': fstr(certified_inner_half_side(delta)),
        'samples_per_segment': samples_per_segment,
        'placements': placed_records,
        'overlap_certificate': {
            'union_area': fstr(mult['union']),
            'sum_areas': fstr(mult['mass']),
            'double_counted_excess': fstr(mult['excess']),
            'second_moment': fstr(mult['second']),
            'sum_pair_intersections': fstr(mult['pair_sum']),
            'cs_lower_bound': fstr(mult['cs_lower_bound']),
            'mean_multiplicity_Q_over_S': fstr(mult['second'] / mult['mass']) if mult['mass'] > 0 else '0/1',
            'curve_areas': {cid: fstr(a) for cid, a in zip(curve_ids, mult['curve_areas'])},
            'multiplicity_histogram': {str(k): fstr(v) for k, v in sorted(mult['histogram'].items())},
        },
        'apex_excised_weighted_cs': excised_out,
        'multiscale_clustering': ms,
    }


def produce(case_spec: dict) -> dict:
    """Produce a complete KT-R01 certificate for a case specification."""
    delta = parse_f(case_spec['delta'])
    rho = parse_f(case_spec['rho'])
    samples_per_segment = int(case_spec['samples_per_segment'])
    family_mode = case_spec['family_mode']

    unique_all, duplicates = build_default_noncongruent_family()
    if family_mode == 'v_fan_4':
        curves = [c for c in unique_all if c['family'] == 'V_2seg']
    elif family_mode == 'mixed_8':
        curves = unique_all
    else:
        raise ValueError(f'unknown family_mode: {family_mode}')

    # Scenario 1: Adversarial arm-0 aligned placement (all curves place segment 0 on +x axis at origin)
    arm0_placements = {c['curve_id']: (F(0), (F(0), F(0))) for c in curves}
    # Excision box around the shared arm-0 / apex bush: [-1/10, 3/5] x [-1/10, 1/10]
    excision_arm0 = (F(-1, 10), F(-1, 10), F(3, 5), F(1, 10))
    sc_arm0 = evaluate_placement_scenario(
        scenario_id='adversarial_arm0_aligned_fan',
        description='All curves aligned on segment 0 from (0,0) along +x to maximize arm-0 overlap; apex/arm-0 bush excised for weighted CS.',
        curves=curves,
        placements=arm0_placements,
        delta=delta,
        rho=rho,
        samples_per_segment=samples_per_segment,
        excision_box=excision_arm0,
    )

    # Scenario 2: Adversarial centroid-clustered placement with distinct Cayley rotations
    # Center every curve's vertex centroid near (0,0) with small Cayley tilts
    tilt_cycle = (F(0), F(1, 4), F(-1, 4), F(1, 2), F(-1, 2), F(1, 3), F(-1, 3), F(1))
    centroid_placements: dict[str, tuple[F, tuple[F, F]]] = {}
    for idx, c in enumerate(curves):
        t = tilt_cycle[idx % len(tilt_cycle)]
        rverts = se2_transform_vertices(c['vertices'], t, (F(0), F(0)))
        n_v = len(rverts)
        mx = sum((v[0] for v in rverts), F(0)) / F(n_v)
        my = sum((v[1] for v in rverts), F(0)) / F(n_v)
        centroid_placements[c['curve_id']] = (t, (-mx, -my))
    excision_center = (F(-1, 8), F(-1, 8), F(1, 8), F(1, 8))
    sc_centroid = evaluate_placement_scenario(
        scenario_id='adversarial_centroid_clustered',
        description='All curves translated so vertex centroids coincide at (0,0) under distinct Cayley rotations to stress-test multiscale clustering.',
        curves=curves,
        placements=centroid_placements,
        delta=delta,
        rho=rho,
        samples_per_segment=samples_per_segment,
        excision_box=excision_center,
    )

    sep_cert = certified_endpoint_separation(curves, delta)

    return {
        'schema': SCHEMA,
        'scope': SCOPE,
        'parent_w20_commit_prefix': PARENT_W20_COMMIT_PREFIX,
        'case_id': case_spec['case_id'],
        'family_mode': family_mode,
        'guards': dict(GUARDS),
        'note': NOTE,
        'r00_baseline': r00_baseline_block(),
        'family': {
            'unique_count': len(curves),
            'deduplicated_removed': duplicates if family_mode == 'mixed_8' else [
                d for d in duplicates if d['congruent_to'] in {c['curve_id'] for c in curves}
            ],
            'curves': [serialize_curve_record(c) for c in curves],
        },
        'se2_universal_endpoint_separation': sep_cert,
        'scenarios': [sc_arm0, sc_centroid],
    }
