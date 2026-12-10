"""Independent bivariate truth oracle for AGPM M16-M22 receipts (sympy + mpmath).

It does NOT import any AGPM code. For each shipped receipt (source + claimed
truth) it recomputes EXISTS/FORALL (x,y) in D : formula by an over-approximate
cylindrical sampling:
  x-critical values = real roots of every y-coefficient, every y-discriminant
  and every pairwise y-resultant of all atom polynomials and of all their
  reducta (leading terms removed), plus the x-domain bounds;
  x samples = critical values + rational points in every gap;
  on every x sample, y samples = real roots of every fiber polynomial plus the
  y-domain bounds plus points in every gap.
Rational x samples are handled exactly (sympy QQ arithmetic, exact zero tests);
irrational algebraic x samples are handled numerically at 80 digits (mpmath),
with |v|<1e-40 treated as zero.  This is a falsification oracle, not a proof.

Usage: python cad_oracle.py <receipts.json> [<receipts.json> ...]
"""
import json, sys, itertools
import sympy as sp
import mpmath
mpmath.mp.dps = 80
X, Y = sp.symbols('x y')
EPS = mpmath.mpf(10) ** -40
FALLBACKS = []


def q(s):
    return sp.Rational(s)


def xpoly(cs):
    return sum(q(c) * X**i for i, c in enumerate(cs))


def atom_poly(atom):
    if 'coeffs' in atom:  # m20 schema: coeffs[k] = x-poly of y^k
        return sp.expand(sum(xpoly(cs) * Y**k for k, cs in enumerate(atom['coeffs'])))
    p = xpoly(atom.get('b', ['0'])) + xpoly(atom.get('a', ['0'])) * Y
    if 'c' in atom:
        p += xpoly(atom['c']) * Y**2
    return sp.expand(p)


def rel(s, r):
    return {'<': s < 0, '<=': s <= 0, '=': s == 0, '!=': s != 0, '>=': s >= 0, '>': s > 0}[r]


def ev(node, signs, atoms):
    k, v = next(iter(node.items()))
    if k == 'atom':
        return rel(signs[v], atoms[v]['relation'])
    if k == 'all':
        return all(ev(n, signs, atoms) for n in v)
    if k == 'any':
        return any(ev(n, signs, atoms) for n in v)
    if k == 'not':
        return not ev(v, signs, atoms)
    raise ValueError(k)


def irreducibles(polys, var):
    out = {}
    for f in polys:
        f = sp.expand(f)
        if f == 0 or not f.has(var):
            continue
        _, fl = sp.factor_list(f, var)
        for g, _m in fl:
            P = sp.Poly(g, var)
            if P.degree() < 1:
                continue
            P = P.monic()
            out[tuple(P.all_coeffs())] = P
    return list(out.values())


def real_points(polys, var):
    """sorted list of (numeric, exact_or_None, minpoly_or_None)."""
    pts = []
    for P in irreducibles(polys, var):
        for r in P.real_roots():
            num = mpmath.mpf(sp.N(r, 90))
            if r.is_Rational:
                pts.append((num, sp.Rational(r), None))
            else:
                pts.append((num, None, P))
    pts.sort(key=lambda t: t[0])
    return pts


def gaps(pts):
    """rational samples in every open gap incl. both tails."""
    if not pts:
        return [sp.Integer(0)]
    out = [sp.floor(sp.Float(pts[0][0], 60)) - 1, sp.ceiling(sp.Float(pts[-1][0], 60)) + 1]
    for (a, _, _), (b, _, _) in zip(pts, pts[1:]):
        if b - a < EPS:
            continue
        out.append(sp.nsimplify(sp.Float((a + b) / 2, 60), rational=True, tolerance=sp.Float((b - a) / 16, 60)))
    return out


def in_bound(num, exact, d):
    lo, hi = d['lower'], d['upper']
    if lo is not None:
        L = q(lo)
        if exact is not None:
            if exact < L or (exact == L and not d['lower_closed']):
                return False
        elif num < mpmath.mpf(sp.N(L, 90)):
            return False
    if hi is not None:
        H = q(hi)
        if exact is not None:
            if exact > H or (exact == H and not d['upper_closed']):
                return False
        elif num > mpmath.mpf(sp.N(H, 90)):
            return False
    return True


def x_critical_polys(P):
    out = []
    for p in P:
        if p == 0:
            continue
        cs = sp.Poly(p, Y).all_coeffs()
        out += cs
        # all reducta
        for k in range(len(cs) - 1):
            red = sp.Poly(cs[k:], Y).as_expr()
            if sp.degree(red, Y) >= 2:
                out.append(sp.discriminant(red, Y))
    reds = []
    for p in P:
        if p == 0:
            continue
        cs = sp.Poly(p, Y).all_coeffs()
        for k in range(len(cs) - 1):
            red = sp.Poly(cs[k:], Y).as_expr()
            if sp.degree(red, Y) >= 1:
                reds.append(red)
    for a, b in itertools.combinations(reds, 2):
        out.append(sp.resultant(a, b, Y))
    return out


def decide(src):
    atoms = src['atoms']
    P = [atom_poly(a) for a in atoms]
    dx, dy = src['domain']['x'], src['domain']['y']
    ybounds = [Y - q(dy[k]) for k in ('lower', 'upper') if dy[k] is not None]
    xs_polys = x_critical_polys(P + ybounds)
    for d in (dx,):
        for k in ('lower', 'upper'):
            if d[k] is not None:
                xs_polys.append(X - q(d[k]))
    xcrit = real_points(xs_polys, X)
    xsamples = [(mpmath.mpf(sp.N(g, 90)), g, None) for g in gaps(xcrit)] + xcrit
    vals = []
    for xnum, xex, xmin in xsamples:
        if not in_bound(xnum, xex, dx):
            continue
        if xex is not None:  # exact fiber
            F = [sp.expand(p.subs(X, xex)) for p in P]
            ypolys = list(F) + [Y - q(dy[k]) for k in ('lower', 'upper') if dy[k] is not None]
            ycrit = real_points(ypolys, Y)
            ys = [(mpmath.mpf(sp.N(g, 90)), g, None) for g in gaps(ycrit)] + ycrit
            for ynum, yex, ymin in ys:
                if not in_bound(ynum, yex, dy):
                    continue
                signs = []
                for f in F:
                    if yex is not None:
                        signs.append(int(sp.sign(f.subs(Y, yex))))
                    elif f.has(Y) and sp.rem(sp.Poly(f, Y), ymin).is_zero:
                        signs.append(0)
                    else:
                        v = sp.N(f.subs(Y, sp.Float(ynum, 85)), 80) if f.has(Y) else sp.N(f, 80)
                        signs.append(0 if v == 0 else (1 if v > 0 else -1))
                vals.append(ev(src['formula'], signs, atoms))
        else:  # algebraic x: numeric fiber, exact zero test for coefficients
            Fc = []
            for p in P:
                cs = sp.Poly(p, Y).all_coeffs() if p != 0 else [sp.Integer(0)]
                numcs = []
                for c in cs:
                    c = sp.expand(c)
                    if c == 0 or (c.has(X) and sp.rem(sp.Poly(c, X), xmin).is_zero):
                        numcs.append(mpmath.mpf(0))
                    else:
                        numcs.append(mpmath.mpf(sp.N(c.subs(X, sp.Float(xnum, 85)), 85)) if c.has(X) else mpmath.mpf(sp.N(c, 85)))
                Fc.append(numcs)
            yr = []
            for numcs in Fc:
                while len(numcs) > 1 and numcs[0] == 0:
                    numcs = numcs[1:]
                if len(numcs) >= 2:
                    try:
                        rts = mpmath.polyroots(numcs, maxsteps=3000, extraprec=800)
                        for r in rts:
                            if abs(mpmath.im(r)) < mpmath.mpf(10) ** -25:
                                yr.append(mpmath.re(r))
                    except mpmath.libmp.libhyper.NoConvergence:
                        FALLBACKS.append(1)
                        # exact fallback: y-roots of res_x(minpoly(alpha), P(x,y)), filtered numerically
                        pidx = Fc.index(numcs) if numcs in Fc else None
                        for Pexact in P:
                            Rr = sp.resultant(xmin.as_expr(), Pexact, X)
                            for b in real_points([Rr], Y):
                                v = mpmath.polyval(numcs, b[0])
                                if abs(v) < mpmath.mpf(10) ** -15 * max([abs(c) for c in numcs] + [mpmath.mpf(1)]):
                                    yr.append(b[0])
            for k in ('lower', 'upper'):
                if dy[k] is not None:
                    yr.append(mpmath.mpf(sp.N(q(dy[k]), 90)))
            yr.sort()
            cl = []
            for r in yr:
                if not cl or r - cl[-1] > mpmath.mpf(10) ** -20:
                    cl.append(r)
            ys = list(cl)
            if not cl:
                ys = [mpmath.mpf(0)]
            else:
                ys += [cl[0] - 1, cl[-1] + 1] + [(a + b) / 2 for a, b in zip(cl, cl[1:])]
            for yv in ys:
                exact_y = None
                for k in ('lower', 'upper'):
                    if dy[k] is not None and abs(yv - mpmath.mpf(sp.N(q(dy[k]), 90))) < EPS:
                        exact_y = q(dy[k])
                if not in_bound(yv, exact_y, dy):
                    continue
                signs = []
                for numcs in Fc:
                    v = mpmath.polyval(numcs, yv)
                    scale = max([abs(c) for c in numcs] + [mpmath.mpf(1)])
                    signs.append(0 if abs(v) < mpmath.mpf(10) ** -18 * scale else (1 if v > 0 else -1))
                vals.append(ev(src['formula'], signs, atoms))
    if src['quantifier'] == 'EXISTS':
        return any(vals)
    return all(vals)


def collect(obj, out):
    if isinstance(obj, dict):
        r = obj.get('receipt')
        if isinstance(r, dict) and isinstance(r.get('source'), dict) and isinstance(r.get('result'), dict) and 'truth' in r['result']:
            out.append((r['source'].get('source_id'), r['source'], r['result']['truth']))
            return
        for v in obj.values():
            collect(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect(v, out)


if __name__ == '__main__':
    total = bad = err = 0
    for f in sys.argv[1:]:
        items = []
        collect(json.load(open(f, encoding='utf-8')), items)
        fb = 0
        for sid, src, truth in items:
            total += 1
            try:
                got = decide(src)
            except Exception as ex:
                err += 1
                print('  ORACLE_ERROR', sid, type(ex).__name__, str(ex)[:120])
                continue
            if got != truth:
                bad += 1; fb += 1
                print('  DISAGREE', sid, 'receipt=', truth, 'oracle=', got, json.dumps(src)[:400])
        print(f'{f}: receipts={len(items)} disagreements={fb}')
    print(f'TOTAL receipts={total} disagreements={bad} oracle_errors={err} numeric_fallbacks={len(FALLBACKS)}')
