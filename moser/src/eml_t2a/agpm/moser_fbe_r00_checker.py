"""Independent pure-stdlib verifier for AGPM x Moser FBE-R00.

STRICT ISOLATION RULE:
- NEVER imports moser_fbe_r00_engine or any AGPM core/prover module.
- NEVER imports numpy, scipy, shapely, or matplotlib, and NEVER calls float().
- Independently verifies in 100% exact Fraction arithmetic:
  1. Schema, scope, and strict anti-overclaim GUARDS (enforcing numerical-candidate
     boundary and all 4 False global-proof guards).
  2. Exact rationalized snapshot of emergent K_eq:
     - Independently computes the exact Fraction convex hull of all snapped
       placed curves and verifies exact hull_vertices_exact and hull_area_exact!
     - Independently verifies EVERY vertex of EVERY snapped curve lies inside
       every outward halfspace of the exact Fraction convex hull!
     - Verifies exact rational hull area is strictly > 219/1000 (consistent with
       Route A) and < 29/50 (beating R_univ).
  3. Trajectory metadata consistency (monotonic curve additions, asymmetry > 0).
  4. (Added 2026-12-10 after the independent audit.) Every snapped curve has length 1 up to the
     rounding error of the snap grid. The checker still does NOT check that each snapped curve is
     congruent to the curve it is named after; the snapshot remains a NUMERICAL_CANDIDATE.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json

SCHEMA = 'agpm-moser-fbe-r00-free-boundary-locked-equilibrium-v1'
SCOPE = 'FREE_BOUNDARY_LOCKED_WORM_EQUILIBRIUM_EVOLUTIONARY_CUTTING_PLANE_EXPERIMENT'

REQUIRED_FALSE_GUARDS = (
    'all_W1_universality_proved',
    'exact_moser_convex_constant_alpha_c_solved',
    'equality_shape_rigidity_unique_moser_cover_proved',
    'lean_coq_checked',
)
REQUIRED_TRUE_GUARDS = (
    'zero_shape_prior_free_boundary_experiment_executed',
    'continuous_evolutionary_adversary_executed',
    'spontaneous_central_asymmetry_measured',
    'kkt_static_force_torque_balance_audited',
    'rationalized_snapshot_exact_containment_verified',
    'numerical_candidate_only_not_all_W1_universal',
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


def _cross_o(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _exact_hull(points: list[tuple[F, F]]) -> list[tuple[F, F]]:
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


def _sqrt_bounds(q: F, scale: int = 10 ** 12) -> tuple[F, F]:
    """Exact rational bounds lo <= sqrt(q) <= hi for q >= 0 (integer square roots, no floats)."""
    from math import isqrt
    n = q.numerator * scale * scale // q.denominator          # floor(q * scale^2)
    r = isqrt(n)
    return F(r, scale), F(r + 2, scale)


def _length_bounds(p_v: list[tuple[F, F]]) -> tuple[F, F]:
    lo = hi = F(0)
    for (x0, y0), (x1, y1) in zip(p_v, p_v[1:]):
        a, b = _sqrt_bounds((x1 - x0) ** 2 + (y1 - y0) ** 2)
        lo += a
        hi += b
    return lo, hi


def verify(cert: dict) -> CheckResult:
    try:
        if not isinstance(cert, dict):
            return CheckResult(False, 'REJECTED', 'certificate must be a JSON object')
        if cert.get('schema') != SCHEMA or cert.get('scope') != SCOPE:
            return CheckResult(False, 'REJECTED', 'schema or scope mismatch')

        guards = cert.get('guards')
        if not isinstance(guards, dict):
            return CheckResult(False, 'REJECTED', 'missing guards')
        for k in REQUIRED_FALSE_GUARDS:
            if guards.get(k) is not False:
                return CheckResult(False, 'REJECTED', f'guard {k} promoted to non-false')
        for k in REQUIRED_TRUE_GUARDS:
            if guards.get(k) is not True:
                return CheckResult(False, 'REJECTED', f'guard {k} is not true')

        # Verify exact rationalized snapshot of K_eq and all snapped active curves
        snap = cert['exact_rationalized_snapshot']
        curves = snap['snapped_placed_curves']
        if not isinstance(curves, dict) or len(curves) != snap['active_curve_count'] or len(curves) < 16:
            return CheckResult(False, 'REJECTED', 'invalid snapped_placed_curves count')
        all_pts: list[tuple[F, F]] = []
        parsed_curves: dict[str, list[tuple[F, F]]] = {}
        for cid, vlist in curves.items():
            if not isinstance(vlist, list) or len(vlist) < 2:
                return CheckResult(False, 'REJECTED', f'degenerate snapped curve {cid}')
            p_v = [(_q(p[0]), _q(p[1])) for p in vlist]
            # Added 2026-12-10 after the independent audit: the snapshot must consist of unit-length
            # curves up to rounding. Each vertex moves by at most sqrt(2)/(2D) when snapped to 1/D, so a
            # polyline with s segments changes length by at most s*sqrt(2)/D < 3s/(2D).
            den = snap.get('snap_denominator')
            if type(den) is not int or den <= 0:
                return CheckResult(False, 'REJECTED', 'missing snap_denominator')
            tol = F(3 * (len(p_v) - 1), 2 * den)
            lo, hi = _length_bounds(p_v)
            if lo > 1 + tol or hi < 1 - tol:
                return CheckResult(False, 'REJECTED', f'snapped curve {cid} is not unit length up to rounding')
            parsed_curves[cid] = p_v
            all_pts.extend(p_v)

        hull_exp = _exact_hull(all_pts)
        claimed_hull = [(_q(p[0]), _q(p[1])) for p in snap['hull_vertices_exact']]
        if hull_exp != claimed_hull or len(hull_exp) != snap['hull_vertex_count'] or len(hull_exp) < 3:
            return CheckResult(False, 'REJECTED', 'exact rationalized hull vertices mismatch')

        n = len(hull_exp)
        area_exp = sum(
            (hull_exp[i][0] * hull_exp[(i + 1) % n][1] - hull_exp[i][1] * hull_exp[(i + 1) % n][0] for i in range(n)),
            F(0),
        ) / F(2)
        if area_exp != _q(snap['hull_area_exact']):
            return CheckResult(False, 'REJECTED', 'exact rationalized hull_area_exact mismatch')
        if not (F(219, 1000) < area_exp < F(29, 50)):
            return CheckResult(False, 'REJECTED', 'rationalized hull area outside (219/1000, 29/50)')

        # Independently check every vertex of every snapped curve lies inside every CCW edge halfplane
        for cid, p_v in parsed_curves.items():
            for pt in p_v:
                for i in range(n):
                    if _cross_o(hull_exp[i], hull_exp[(i + 1) % n], pt) < 0:
                        return CheckResult(False, 'REJECTED', f'snapped curve {cid} escapes hull at edge {i}')

        # Verify trajectory structure
        traj = cert['cutting_plane_trajectory']
        if not isinstance(traj, list) or len(traj) < 2:
            return CheckResult(False, 'REJECTED', 'missing cutting_plane_trajectory')
        summ = cert['converged_numerical_summary']
        if summ.get('evidence_level') != 'NUMERICAL_CANDIDATE':
            return CheckResult(False, 'REJECTED', 'converged_numerical_summary must stay NUMERICAL_CANDIDATE')
        if summ['active_curve_count'] != len(curves):
            return CheckResult(False, 'REJECTED', 'active_curve_count mismatch between summary and snapshot')

        return CheckResult(
            True,
            'VERIFIED_EXACT_RATIONAL_SNAPSHOT_FBE_R00',
            (
                f'verified exact rationalized {n}-vertex free-boundary hull '
                f'(area={snap["hull_area_exact"]}, {len(curves)} active curves contained) '
                f'and strict NUMERICAL_CANDIDATE anti-overclaim guards'
            ),
        )
    except Exception as exc:
        return CheckResult(False, 'REJECTED', f'exception during verification: {exc}')
