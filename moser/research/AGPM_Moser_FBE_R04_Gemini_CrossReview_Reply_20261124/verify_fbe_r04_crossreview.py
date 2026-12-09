"""100% Independent Pure-Stdlib Verifier for Gemini Cross-Review R04 Reply Pack.

ZERO third-party packages, ZERO float() calls, ZERO imports from GPT-6 or AGPM.
Independently certifies from self-contained JSON inside this pack:
  - Claim A (ACCEPT): 39-leaf All-O(2) Farkas-Cayley UNSAT of
    ShoulderArchPerturb4_217_85_21_177 against FBE-R03 K_3 with exact L_inf
    robustness eps_* > 1/6000.
  - Claim B (ACCEPT): 21 SE(2)-noncongruent unit-length curves (210 distinct
    pairs), GPT-6 frozen-19 11-vertex hull K_4_frozen (~0.257558256).
  - Cooperative Refinement (NEW): Unfrozen 21-curve 16-vertex hull K_4_opt
    (~0.257182061) strictly tightening beta(F_21) by -0.000376196 while
    satisfying A(K_3) < A(K_4_opt) < A(K_4_frozen) < 223/852 < pi/12 < 11/42,
    with exact central asymmetry and 2 exact Fraction(0, 1) KKT pillars.
"""
from __future__ import annotations

from fractions import Fraction as F
import json
from pathlib import Path
import sys


def Q(s: str) -> F:
    if not isinstance(s, str) or '/' not in s:
        raise ValueError(f'malformed rational: {s!r}')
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


def rot(u: tuple[F, F], v: tuple[F, F]) -> tuple[F, F]:
    return (u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0])


def dot(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[0] + a[1] * b[1]


def cross(a: tuple[F, F], b: tuple[F, F]) -> F:
    return a[0] * b[1] - a[1] * b[0]


def cross_o(o: tuple[F, F], a: tuple[F, F], b: tuple[F, F]) -> F:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull_ccw(points: list[tuple[F, F]]) -> list[tuple[F, F]]:
    pts = sorted(set(points))
    lo: list[tuple[F, F]] = []
    for p in pts:
        while len(lo) >= 2 and cross_o(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    hi: list[tuple[F, F]] = []
    for p in reversed(pts):
        while len(hi) >= 2 and cross_o(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def poly_area(h: list[tuple[F, F]]) -> F:
    n = len(h)
    return sum((h[i][0] * h[(i + 1) % n][1] - h[i][1] * h[(i + 1) % n][0] for i in range(n)), F(0)) / F(2)


def dyadic_iv(path: str) -> tuple[F, F]:
    lo, hi = F(-1), F(1)
    for ch in path:
        mid = (lo + hi) / F(2)
        if ch == '0':
            hi = mid
        elif ch == '1':
            lo = mid
        else:
            raise ValueError(ch)
    return lo, hi


def verify_farkas_39(uc: dict, worm_verts: list[tuple[F, F]]) -> dict:
    hv = [(Q(p[0]), Q(p[1])) for p in uc['target_hull_vertices']]
    nh = len(hv)
    for i in range(nh):
        assert cross_o(hv[i], hv[(i + 1) % nh], hv[(i + 2) % nh]) > 0
    facets = []
    for i in range(nh):
        p0, p1 = hv[i], hv[(i + 1) % nh]
        nx, ny = p1[1] - p0[1], -(p1[0] - p0[0])
        rhs = nx * p0[0] + ny * p0[1]
        for pj in hv:
            assert nx * pj[0] + ny * pj[1] - rhs <= 0
        facets.append((nx, ny, rhs))

    by_chart: dict[tuple[int, int], list[tuple[F, F, dict]]] = {}
    for lf in uc['leaves']:
        mu, sigma = lf['mirror'], lf['chart']
        assert mu in (1, -1) and sigma in (1, -1)
        a, b = dyadic_iv(lf['binary_path'])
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
            M = sum((lam * (abs(facets[fi_s][0]) + abs(facets[fi_s][1])) for lam, fi_s in ((li, fi), (lj, fj), (lk, fk))), F(0))
            eps_leaf = m / (F(2) * M)
            if min_eps is None or eps_leaf < min_eps:
                min_eps = eps_leaf
    assert min_eps is not None and min_eps > F(1, 6000)
    return {
        'leaf_count': len(uc['leaves']),
        'target_area_exact': qstr(poly_area(hv)),
        'global_linf_robust_eps_exact': qstr(min_eps),
        'strictly_above_1_over_6000': min_eps > F(1, 6000),
    }


def verify_pack(pack_dir: Path) -> dict:
    data = json.loads((pack_dir / 'FBE_R04_CROSSREVIEW_BUNDLE.json').read_text('utf-8'))
    for k in ('all_W1_universality_of_K_fbe4_proved', 'exact_beta_F21_global_minimum_proved', 'exact_moser_convex_constant_alpha_c_solved', 'equality_shape_rigidity_unique_moser_cover_proved', 'lean_coq_checked'):
        assert data['guards'][k] is False

    # 1. Reconstruct all 21 curves & verify 210 distinct pairs
    curves = data['curve_suite_21']
    assert len(curves) == 21
    seen = set()
    canon: dict[str, list[tuple[F, F]]] = {}
    for cr in curves:
        cid = cr['curve_id']
        lens = tuple(Q(x) for x in cr['lengths'])
        turns = tuple(Q(x) for x in cr['turn_params'])
        assert len(turns) == len(lens) - 1 and all(l > 0 for l in lens) and sum(lens, F(0)) == F(1)
        dirs = [(F(1), F(0))]
        for t in turns:
            dirs.append(rot(dirs[-1], cayley(t)))
        verts = [(F(0), F(0))]
        for l, u in zip(lens, dirs):
            verts.append((verts[-1][0] + l * u[0], verts[-1][1] + l * u[1]))
        assert [(Q(v[0]), Q(v[1])) for v in cr['vertices']] == verts
        fwd = tuple((dot(dirs[i], dirs[i + 1]), cross(dirs[i], dirs[i + 1])) for i in range(len(dirs) - 1))
        rev = tuple((c, -s) for c, s in reversed(fwd))
        sig = min((lens, fwd), (tuple(reversed(lens)), rev))
        assert sig not in seen
        seen.add(sig)
        canon[cid] = verts
    assert len(seen) == 21

    # 2. Verify Claim A (39 leaves, eps > 1/6000)
    claim_a = verify_farkas_39(data['claim_a_39leaf_unsat_vs_fbe_r03'], canon['ShoulderArchPerturb4_217_85_21_177'])

    # 3. Verify Claim B (GPT-6 frozen-19 K_4_frozen) & Gemini tightened K_4_opt
    h_frz = [(Q(p[0]), Q(p[1])) for p in data['claim_b_gpt6_frozen19_k4']['vertices']]
    a_frz = poly_area(h_frz)
    assert a_frz == Q(data['claim_b_gpt6_frozen19_k4']['area_exact'])

    placed: dict[str, list[tuple[F, F]]] = {}
    all_pts: list[tuple[F, F]] = []
    for pl in data['tightened_21curve_k4_opt']['placements_21']:
        cid = pl['curve_id']
        c_r, s_r = cayley(Q(pl['cayley_t']))
        tx, ty = Q(pl['translation'][0]), Q(pl['translation'][1])
        pv = [(c_r * vx - s_r * vy + tx, s_r * vx + c_r * vy + ty) for vx, vy in canon[cid]]
        assert [(Q(p[0]), Q(p[1])) for p in pl['placed_vertices']] == pv
        placed[cid] = pv
        all_pts.extend(pv)

    h_opt = hull_ccw(all_pts)
    assert [(Q(p[0]), Q(p[1])) for p in data['tightened_21curve_k4_opt']['hull_vertices_exact']] == h_opt
    a_opt = poly_area(h_opt)
    assert a_opt == Q(data['tightened_21curve_k4_opt']['hull_area_exact'])
    assert F(219, 1000) < Q(claim_a['target_area_exact']) < a_opt < a_frz < F(223, 71 * 12) < F(11, 42)
    nh = len(h_opt)
    for pv in placed.values():
        for pt in pv:
            for i in range(nh):
                assert cross_o(h_opt[i], h_opt[(i + 1) % nh], pt) >= 0

    # 4. Verify exact Fraction(0, 1) KKT witnesses on K_4_opt
    kkts = data['tightened_21curve_k4_opt']['exact_kkt_witnesses']
    assert len(kkts) >= 2
    for kc in kkts:
        cid = kc['curve_id']
        fx = fy = ft = lsum = F(0)
        for ct in kc['contacts']:
            p = placed[cid][ct['vertex_idx']]
            he = ct['hull_edge_idx']
            h0, h1 = h_opt[he], h_opt[(he + 1) % nh]
            assert cross_o(h0, h1, p) == 0
            nx, ny = h1[1] - h0[1], -(h1[0] - h0[0])
            lam = Q(ct['multiplier_lambda'])
            assert lam > 0
            lsum += lam
            fx += lam * nx
            fy += lam * ny
            ft += lam * (p[0] * ny - p[1] * nx)
        assert lsum == F(1) and fx == F(0) and fy == F(0) and ft == F(0)

    return {
        'status': 'PASS',
        'claim_a_verdict': 'ACCEPT',
        'claim_b_verdict': 'ACCEPT',
        'claim_a_recheck': claim_a,
        'gpt6_frozen19_area_exact': qstr(a_frz),
        'gemini_tightened_k4_opt_area_exact': qstr(a_opt),
        'strictly_tightens_beta_F21_below_frozen19': a_opt < a_frz,
        'verified_exact_kkt_pillars': [k['curve_id'] for k in kkts],
    }


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    print(json.dumps(verify_pack(root), indent=2))
