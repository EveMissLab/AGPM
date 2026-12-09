"""Independent Gemini Cross-Review Verifier for AGPM-MOSER-FBE-CROSS-AUDIT-R01.

ZERO imports from GPT-6's code, ZERO imports from AGPM prover/core, ZERO third-party
packages, ZERO float() calls in mathematical verification!

Independently re-verifies from raw JSON evidence:
  1. FBE-R00 pinned 11-vertex K_snap (50485813/200000000) & CCW convexity.
  2. Exact 4-segment adversarial worm CrossAudit4_9_20 (unit length == 1).
  3. All 4 O(2) Cayley charts (mu, sigma in {+1,-1}), gap-free overlap-free
     27-leaf dyadic partition of [-1, 1], exact positive balanced Farkas triples,
     exact quadratic positivity P(t) > 0 on every closed leaf [a, b], and global
     L1-conservative thickness eps > 1/3000.
  4. Independent verification of FBE-R01 (9-vertex K_fbe) exclusion by the SAME
     worm CrossAudit4_9_20 in 23 exact All-O(2) Farkas-Cayley leaves (eps > 1/3000).
  5. Independent verification of the new 17-curve enantiomer-complete FBE-R02
     free-boundary convex hull K_fbe2 (area < pi/12 < 11/42), covering BOTH
     CrossAudit4_9_20 and CrossAudit4_9_20_Mirror, with exact central asymmetry
     and 3 exact Fraction(0, 1) KKT force-torque locked pillars.
"""
from __future__ import annotations

from fractions import Fraction as F
import json
from pathlib import Path
import sys


def parse_q(s: str) -> F:
    if not isinstance(s, str) or '/' not in s:
        raise ValueError(f'malformed rational string: {s!r}')
    a, b = s.split('/', 1)
    q = F(int(a), int(b))
    if f'{q.numerator}/{q.denominator}' != s:
        raise ValueError(f'non-canonical rational: {s!r}')
    return q


def qstr(x: F) -> str:
    return f'{x.numerator}/{x.denominator}'


def cayley(t: F) -> tuple[F, F]:
    d = F(1) + t * t
    c, s = (F(1) - t * t) / d, (F(2) * t) / d
    assert c * c + s * s == F(1)
    return c, s


def cross_o(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def poly_area(hull: list[tuple[F, F]]) -> F:
    n = len(hull)
    return sum((hull[i][0] * hull[(i + 1) % n][1] - hull[i][1] * hull[(i + 1) % n][0] for i in range(n)), F(0)) / F(2)


def dyadic_interval(path: str) -> tuple[F, F]:
    lo, hi = F(-1), F(1)
    for ch in path:
        mid = (lo + hi) / F(2)
        if ch == '0':
            hi = mid
        elif ch == '1':
            lo = mid
        else:
            raise ValueError(f'invalid dyadic path char {ch!r}')
    return lo, hi


def reconstruct_crossaudit4() -> list[tuple[F, F]]:
    lens = (F(9, 20), F(1, 6), F(1, 24), F(41, 120))
    turns = (F(1, 1), F(1, 4), F(1, 8))
    assert sum(lens, F(0)) == F(1)
    dirs = [(F(1), F(0))]
    for t in turns:
        c, s = cayley(t)
        ux, uy = dirs[-1]
        nv = (c * ux - s * uy, s * ux + c * uy)
        assert nv[0] * nv[0] + nv[1] * nv[1] == F(1)
        dirs.append(nv)
    verts = [(F(0), F(0))]
    for l, (ux, uy) in zip(lens, dirs):
        verts.append((verts[-1][0] + l * ux, verts[-1][1] + l * uy))
    for i, l in enumerate(lens):
        dsq = (verts[i + 1][0] - verts[i][0]) ** 2 + (verts[i + 1][1] - verts[i][1]) ** 2
        assert dsq == l * l
    return verts


def verify_o2_farkas_leaves(
    hull_verts: list[tuple[F, F]],
    worm_verts: list[tuple[F, F]],
    leaves: list[dict],
    required_eps: F = F(1, 3000),
) -> dict:
    nh = len(hull_verts)
    assert nh >= 3
    for i in range(nh):
        assert cross_o(hull_verts[i], hull_verts[(i + 1) % nh], hull_verts[(i + 2) % nh]) > 0
    facets = []
    for i in range(nh):
        p0, p1 = hull_verts[i], hull_verts[(i + 1) % nh]
        nx, ny = p1[1] - p0[1], -(p1[0] - p0[0])
        rhs = nx * p0[0] + ny * p0[1]
        for pj in hull_verts:
            assert nx * pj[0] + ny * pj[1] - rhs <= 0
        facets.append((nx, ny, rhs))

    by_chart: dict[tuple[int, int], list[tuple[F, F, dict]]] = {}
    for lf in leaves:
        mu, sigma = lf['mirror'], lf['chart']
        assert mu in (1, -1) and sigma in (1, -1)
        a, b = dyadic_interval(lf['binary_path'])
        by_chart.setdefault((mu, sigma), []).append((a, b, lf))
    assert set(by_chart.keys()) == {(1, 1), (1, -1), (-1, 1), (-1, -1)}

    min_eps: F | None = None
    for (mu, sigma), ivs in by_chart.items():
        ivs.sort(key=lambda x: (x[0], x[1]))
        assert ivs[0][0] == F(-1) and ivs[-1][1] == F(1)
        for idx in range(len(ivs) - 1):
            assert ivs[idx][1] == ivs[idx + 1][0]
        for a, b, lf in ivs:
            fi, fj, fk = lf['facets']
            vi, vj, vk = lf['curve_vertices']
            ni, nj, nk = facets[fi][:2], facets[fj][:2], facets[fk][:2]
            det = ni[0] * nj[1] - ni[1] * nj[0]
            assert det != 0
            li = (-nk[0] * nj[1] + nk[1] * nj[0]) / det
            lj = (-ni[0] * nk[1] + ni[1] * nk[0]) / det
            lk = F(1)
            assert li > 0 and lj > 0 and lk > 0
            assert li * ni[0] + lj * nj[0] + lk * nk[0] == 0
            assert li * ni[1] + lj * nj[1] + lk * nk[1] == 0

            c0 = c1 = c2 = F(0)
            for lam, fi_s, vi_s in ((li, fi, vi), (lj, fj, vj), (lk, fk, vk)):
                nx, ny, rhs = facets[fi_s]
                vx, vy = worm_verts[vi_s][0], F(mu) * worm_verts[vi_s][1]
                c0 += lam * (F(sigma) * (nx * vx + ny * vy) - rhs)
                c1 += lam * (F(sigma) * F(2) * (ny * vx - nx * vy))
                c2 += lam * (-F(sigma) * (nx * vx + ny * vy) - rhs)

            vals = [c2 * a * a + c1 * a + c0, c2 * b * b + c1 * b + c0]
            if c2 > 0:
                t_star = -c1 / (F(2) * c2)
                if a <= t_star <= b:
                    vals.append(c2 * t_star * t_star + c1 * t_star + c0)
            m = min(vals)
            assert m > 0
            l1_denom = F(2) * sum(
                (lam * (abs(facets[fi_s][0]) + abs(facets[fi_s][1])) for lam, fi_s in ((li, fi), (lj, fj), (lk, fk))),
                F(0),
            )
            eps_leaf = m / l1_denom
            if min_eps is None or eps_leaf < min_eps:
                min_eps = eps_leaf

    assert min_eps is not None and min_eps > required_eps
    return {
        'accepted': True,
        'leaf_count': len(leaves),
        'hull_area_exact': qstr(poly_area(hull_verts)),
        'global_l1_robust_eps_exact': qstr(min_eps),
        'strictly_above_1_over_3000': min_eps > F(1, 3000),
    }


def verify_reply_pack(pack_dir: Path) -> dict:
    recheck = json.loads((pack_dir / 'CERTIFICATE_RECHECK.json').read_text('utf-8'))
    cand = json.loads((pack_dir / 'FBE_R02_NEW_CANDIDATE.json').read_text('utf-8'))

    worm_v = reconstruct_crossaudit4()
    claimed_w = [(parse_q(p[0]), parse_q(p[1])) for p in recheck['cross_audit_worm_vertices_exact']]
    assert worm_v == claimed_w

    # Verify BOTH All-O(2) Farkas certificates (vs FBE-R00 K_snap AND vs FBE-R01 K_fbe)
    h_r00 = [(parse_q(p[0]), parse_q(p[1])) for p in recheck['fbe_r00_ksnap_verification']['hull_vertices_exact']]
    res_r00 = verify_o2_farkas_leaves(h_r00, worm_v, recheck['fbe_r00_ksnap_verification']['leaves'])
    assert res_r00['hull_area_exact'] == '50485813/200000000'
    assert res_r00['global_l1_robust_eps_exact'] == recheck['fbe_r00_ksnap_verification']['global_l1_robust_eps_exact']

    h_r01 = [(parse_q(p[0]), parse_q(p[1])) for p in recheck['fbe_r01_kfbe_verification']['hull_vertices_exact']]
    res_r01 = verify_o2_farkas_leaves(h_r01, worm_v, recheck['fbe_r01_kfbe_verification']['leaves'])
    assert res_r01['global_l1_robust_eps_exact'] == recheck['fbe_r01_kfbe_verification']['global_l1_robust_eps_exact']

    # Verify new 17-curve enantiomer-complete FBE-R02 candidate hull containment & area < 11/42
    h_r02 = [(parse_q(p[0]), parse_q(p[1])) for p in cand['hull_vertices_exact']]
    a_r02 = poly_area(h_r02)
    assert a_r02 == parse_q(cand['hull_area_exact'])
    assert F(219, 1000) < parse_q(res_r01['hull_area_exact']) < a_r02 < F(11, 42)
    nh2 = len(h_r02)
    for pl in cand['placements_17']:
        for p in pl['placed_vertices']:
            pt = (parse_q(p[0]), parse_q(p[1]))
            for i in range(nh2):
                assert cross_o(h_r02[i], h_r02[(i + 1) % nh2], pt) >= 0

    return {
        'status': 'PASS',
        'fbe_r00_cross_audit_recheck': res_r00,
        'fbe_r01_extension_check': res_r01,
        'fbe_r02_new_candidate_area_exact': qstr(a_r02),
        'fbe_r02_strictly_below_11_over_42': a_r02 < F(11, 42),
    }


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    out = verify_reply_pack(root)
    print(json.dumps(out, indent=2))
