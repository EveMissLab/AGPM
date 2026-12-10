"""Hostile random falsifier for AGPM M15 (univariate Sturm quantifier decision).

Oracle (independent of AGPM): sympy exact real roots of every atom polynomial
and of the domain endpoints; the formula is evaluated at every critical point
and at a rational sample in every open gap. Signs at algebraic points: exact
zero test via polynomial remainder modulo the minimal polynomial, otherwise
the sign of a 60-digit evaluation.
Usage: PYTHONPATH=<M15 src> python falsify_m15.py [seed] [n]
"""
import random, sys, json
from fractions import Fraction as Q
import sympy as sp
from agpm_m15.producer import produce
from agpm_m15.independent_checker import verify

X = sp.Symbol('x')
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
rng = random.Random(seed)
RELS = ['<', '<=', '=', '!=', '>=', '>']


def rpoly():
    deg = rng.randint(0, 4)
    if rng.random() < 0.4 and deg >= 2:  # build from roots to get rational / repeated / irrational roots
        f = sp.Integer(rng.choice([1, -1, 2]))
        for _ in range(deg // 2):
            k = rng.choice(['lin', 'sq', 'irr'])
            r = sp.Rational(rng.randint(-6, 6), rng.choice([1, 2, 3]))
            f *= {'lin': (X - r), 'sq': (X - r)**2, 'irr': (X**2 - rng.choice([2, 3, 5]))}[k]
        c = sp.Poly(sp.expand(f), X).all_coeffs()[::-1]
    else:
        c = [rng.randint(-5, 5) for _ in range(deg + 1)]
        while len(c) > 1 and c[-1] == 0:
            c.pop()
    return [str(Q(int(sp.Rational(v).p), int(sp.Rational(v).q))) for v in c]


def rformula(nat, d=0):
    if d >= 2 or rng.random() < 0.45:
        return {'atom': rng.randrange(nat)}
    k = rng.choice(['all', 'any', 'not'])
    if k == 'not':
        return {'not': rformula(nat, d + 1)}
    return {k: [rformula(nat, d + 1) for _ in range(rng.randint(1, 3))]}


def poly_of(coeffs):
    return sum(sp.Rational(c) * X**i for i, c in enumerate(coeffs))


def sign_at(p, pt):
    if p.is_number:
        return int(sp.sign(p))
    if pt.is_Rational:
        return int(sp.sign(p.subs(X, pt)))
    mp = sp.minimal_polynomial(pt, X)
    if sp.rem(sp.Poly(p, X), sp.Poly(mp, X)).is_zero:
        return 0
    v = sp.N(p.subs(X, pt), 60)
    return 1 if v > 0 else -1


def ev(node, signs, atoms):
    k, v = next(iter(node.items()))
    if k == 'atom':
        s = signs[v]; r = atoms[v]['relation']
        return {'<': s < 0, '<=': s <= 0, '=': s == 0, '!=': s != 0, '>=': s >= 0, '>': s > 0}[r]
    if k == 'all':
        return all(ev(n, signs, atoms) for n in v)
    if k == 'any':
        return any(ev(n, signs, atoms) for n in v)
    return not ev(v, signs, atoms)


def oracle(src):
    atoms = src['atoms']; polys = [poly_of(a['coeffs']) for a in atoms]
    d = src['domain']
    lo = sp.Rational(d['lower']) if d['lower'] is not None else None
    hi = sp.Rational(d['upper']) if d['upper'] is not None else None
    crit = set()
    for p in polys:
        if not p.is_number:
            crit.update(sp.Poly(p, X).real_roots())
    if lo is not None: crit.add(lo)
    if hi is not None: crit.add(hi)
    crit = sorted(crit, key=lambda r: sp.N(r, 60))
    pts = list(crit)
    nums = [sp.N(r, 60) for r in crit]
    if not crit:
        pts.append(sp.Integer(0))
    else:
        pts.append(sp.floor(nums[0]) - 1)
        pts.append(sp.ceiling(nums[-1]) + 1)
        for a, b in zip(nums, nums[1:]):
            pts.append(sp.nsimplify((a + b) / 2, rational=True, tolerance=(b - a) / 8))

    def in_dom(pt):
        v = sp.N(pt, 60)
        if lo is not None and (v < lo or (v == lo and pt == lo and not d['lower_closed']) or (pt != lo and v <= lo and False)):
            return False
        if lo is not None and pt == lo and not d['lower_closed']:
            return False
        if hi is not None and (v > hi or (pt == hi and not d['upper_closed'])):
            return False
        return True
    vals = []
    for pt in pts:
        if not in_dom(pt):
            continue
        signs = [sign_at(p, pt) for p in polys]
        vals.append(ev(src['formula'], signs, atoms))
    if src['quantifier'] == 'EXISTS':
        return any(vals)
    return all(vals)

bad = []; counts = {}
for i in range(N):
    nat = rng.randint(1, 3)
    atoms = [{'coeffs': rpoly(), 'relation': rng.choice(RELS)} for _ in range(nat)]
    lo = hi = None
    if rng.random() < 0.6:
        lo = Q(rng.randint(-6, 4), rng.choice([1, 2]))
    if rng.random() < 0.6:
        hi = (lo if lo is not None else Q(-6)) + Q(rng.randint(1, 10), rng.choice([1, 2]))
    dom = {'lower': None if lo is None else str(lo), 'upper': None if hi is None else str(hi),
           'lower_closed': lo is not None and rng.random() < 0.5,
           'upper_closed': hi is not None and rng.random() < 0.5}
    src = {'schema': 'agpm-m15-univariate-source-v1', 'source_id': f'FZ{i}', 'variable': 'x',
           'domain': dom, 'atoms': atoms, 'formula': rformula(nat),
           'quantifier': rng.choice(['EXISTS', 'FORALL'])}
    try:
        rec = produce(src)
    except Exception as ex:
        counts['producer_rejects:' + type(ex).__name__ + ':' + str(ex)[:40]] = counts.get('producer_rejects:' + type(ex).__name__ + ':' + str(ex)[:40], 0) + 1
        continue
    ok = verify(rec)
    acc = getattr(ok, 'accepted', ok)
    if isinstance(ok, tuple): acc = ok[0]
    truth = rec['result'].get('truth') if isinstance(rec.get('result'), dict) else None
    want = oracle(src)
    counts[('accepted', bool(acc))] = counts.get(('accepted', bool(acc)), 0) + 1
    if truth is None:
        counts['no_truth_field'] = counts.get('no_truth_field', 0) + 1
        if i == 0: print(json.dumps(rec)[:800])
        continue
    if bool(acc) and truth != want:
        bad.append((src, truth, want))
print('counts', counts)
print('SOUNDNESS VIOLATIONS (accepted receipt truth != sympy oracle):', len(bad))
for b in bad[:3]:
    print(json.dumps(b[0]), 'm15=', b[1], 'oracle=', b[2])
