"""Hostile random falsifier for AGPM M0 core and M1 prover/checker.

Truth oracle: mpmath at 60 digits for pi, exact Fraction for everything else.
For every certificate the M1 checker ACCEPTS, sample rational points in the
half-open box and test the claim:
  EMPTY_PROVED  -> no sample satisfies the formula
  FULL_PROVED   -> every sample satisfies the formula
  WITNESS_PROVED-> the witness point satisfies the formula and lies in the box
Also tests M0 certified_pi(terms) against mpmath pi for terms 1..30 and
outer_box_shell on random boxes.
Usage: PYTHONPATH=src python falsify_m0_m1.py [seed] [n]
"""
import random, sys
from fractions import Fraction as F
import mpmath
mpmath.mp.dps = 60
PI = mpmath.pi

from eml_t2a.agpm.core import RationalBox, certified_pi, outer_box_shell
from eml_t2a.agpm.m1_formula import Band, Affine, OuterPi, InnerPi, AllOf, AnyOf, Negate
from eml_t2a.agpm.m1_prover import make_certificate
from eml_t2a.agpm.m1_checker import verify_certificate

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
rng = random.Random(seed)


def mpf(q):
    return mpmath.mpf(q.numerator) / q.denominator


def truth(e, p):
    if isinstance(e, Band):
        return e.lower <= p[e.axis] < e.upper
    if isinstance(e, Affine):
        v = sum(c * x for c, x in zip(e.coeffs, p)) + e.bias
        return v < 0 if e.relation == 'lt' else v <= 0
    if isinstance(e, OuterPi):
        d = mpmath.sqrt(mpf((p[0]-e.center[0])**2 + (p[1]-e.center[1])**2))
        return e.shell*PI <= d < (e.shell+1)*PI
    if isinstance(e, InnerPi):
        d = mpmath.sqrt(mpf((p[0]-e.center[0])**2 + (p[1]-e.center[1])**2))
        R = mpf(e.radius)
        r = lambda n: R*(1 - PI**(-n))
        return r(e.shell) <= d < r(e.shell+1)
    if isinstance(e, AllOf):
        return truth(e.left, p) and truth(e.right, p)
    if isinstance(e, AnyOf):
        return truth(e.left, p) or truth(e.right, p)
    if isinstance(e, Negate):
        return not truth(e.child, p)
    raise TypeError(e)


def rq(lo, hi, den=8):
    return F(rng.randint(lo*den, hi*den), den)


def ratom():
    k = rng.randrange(4)
    if k == 0:
        a = rq(-6, 6); return Band(rng.randrange(2), a, a + F(rng.randint(1, 24), 4))
    if k == 1:
        return Affine((rq(-3, 3, 2), rq(-3, 3, 2)), rq(-6, 6, 2), rng.choice(['lt', 'le']))
    if k == 2:
        return OuterPi((rq(-3, 3, 2), rq(-3, 3, 2)), rng.randrange(3))
    return InnerPi((rq(-2, 2, 2), rq(-2, 2, 2)), F(rng.randint(1, 8), 2), rng.randrange(4))


def rexpr(d=0):
    if d >= 2 or rng.random() < 0.4:
        return ratom()
    k = rng.randrange(3)
    if k == 0: return AllOf(rexpr(d+1), rexpr(d+1))
    if k == 1: return AnyOf(rexpr(d+1), rexpr(d+1))
    return Negate(rexpr(d+1))


def samples(box, n=9):
    (x0, x1), (y0, y1) = box.axes
    pts = []
    for i in range(n):
        for j in range(n):
            pts.append((x0 + (x1-x0)*F(i, n), y0 + (y1-y0)*F(j, n)))
    return pts

bad = []
# 1. pi bounds
for t in range(1, 31):
    pi = certified_pi(t)
    if not (mpf(pi.lower) < PI < mpf(pi.upper)):
        bad.append(('pi', t))
print('pi bounds terms 1..30 checked; bad:', [b for b in bad if b[0] == 'pi'])

# 2. M0 outer_box_shell
pi = certified_pi(6)
m0_counts = {}
for _ in range(N):
    x0, y0 = rq(-8, 8, 4), rq(-8, 8, 4)
    box = RationalBox(((x0, x0 + F(rng.randint(1, 16), 4)), (y0, y0 + F(rng.randint(1, 16), 4))))
    c = (rq(-2, 2, 2), rq(-2, 2, 2)); n = rng.randrange(4)
    cert = outer_box_shell(box, c, n, pi)
    m0_counts[cert.status] = m0_counts.get(cert.status, 0) + 1
    e = OuterPi(c, n)
    vals = [truth(e, p) for p in samples(box)]
    if cert.status == 'EMPTY_PROVED' and any(vals): bad.append(('m0-empty', box, c, n))
    if cert.status == 'FULL_PROVED' and not all(vals): bad.append(('m0-full', box, c, n))
print('M0 outer_box_shell statuses', m0_counts)

# 3. M1 prover + checker
counts = {}
for _ in range(N):
    e = rexpr()
    x0, y0 = rq(-6, 6, 4), rq(-6, 6, 4)
    box = RationalBox(((x0, x0 + F(rng.randint(1, 12), 4)), (y0, y0 + F(rng.randint(1, 12), 4))))
    kw = {'split_depth': rng.randrange(3)}
    if rng.random() < 0.3:
        kw['witness'] = (rq(-6, 6, 4), rq(-6, 6, 4))
    try:
        cert = make_certificate(e, box, **kw)
    except Exception as ex:
        counts['producer_error'] = counts.get('producer_error', 0) + 1
        continue
    chk = verify_certificate(cert)
    st = cert['claim'] if chk.accepted else 'NOT_ACCEPTED:' + cert['claim']
    counts[st] = counts.get(st, 0) + 1
    if not chk.accepted:
        continue
    if cert['claim'] == 'EMPTY_PROVED' and any(truth(e, p) for p in samples(box)):
        bad.append(('m1-empty', cert))
    if cert['claim'] == 'FULL_PROVED' and not all(truth(e, p) for p in samples(box)):
        bad.append(('m1-full', cert))
    if cert['claim'] == 'WITNESS_PROVED':
        w = tuple(F(v) for v in cert['witness'])
        if not (box.contains(w) and truth(e, w)):
            bad.append(('m1-witness', cert))
print('M1 claim counts', counts)
print('SOUNDNESS VIOLATIONS:', len(bad))
for b in bad[:5]:
    print(b)
