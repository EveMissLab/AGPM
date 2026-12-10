"""Hostile random falsifier for AGPM M8 (Fourier-Motzkin one-fiber quantifier).

Geometry is kept trivially FULL (formula Band(0,0,4), the replay's own microcell,
base box inside the replay's BASE [1,2)^2), so only the FM fiber claim is tested.
Exact oracle: for a rational base point x, the feasible y-set of the constraints
inside the half-open fiber [a,b) is an interval computed exactly.
  ALL_BASE_SOME_REAL_FIBER_PROVED -> every sampled x has a feasible y
  ALL_BASE_NO_REAL_FIBER_PROVED   -> no sampled x has a feasible y
Usage: PYTHONPATH=src python falsify_m8.py [seed] [n]
"""
import random, sys
from fractions import Fraction as F
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m8_elimination import make_m8_certificate
from eml_t2a.agpm.m8_checker import verify_m8_certificate

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
rng = random.Random(seed)
CELL = (PiMicroCell((F(0), F(0)), 0, 0, 0, 2, 0),)
FORM = Band(0, F(0), F(4))


def feasible(rows, x, a, b):
    # y in [a,b) ; each row c0 x0 + c1 x1 + cy y + bias rel 0
    lo, lo_open = a, False
    hi, hi_open = b, True
    for r in rows:
        c0, c1, cy = r.coeffs
        k = c0*x[0] + c1*x[1] + r.bias
        strict = r.relation == 'lt'
        if cy == 0:
            if (k >= 0) if strict else (k > 0):
                return False
            continue
        t = -k / cy
        if cy > 0:  # y < t or y <= t
            if t < hi or (t == hi and strict and not hi_open):
                hi, hi_open = t, strict
            elif t == hi and strict:
                hi_open = True
        else:       # y > t or y >= t
            if t > lo or (t == lo and strict and not lo_open):
                lo, lo_open = t, strict
            elif t == lo and strict:
                lo_open = True
    if lo < hi:
        return True
    if lo == hi:
        return not lo_open and not hi_open
    return False


def rrow():
    c = tuple(F(rng.randint(-3, 3), rng.choice([1, 2])) for _ in range(3))
    return LinearBound(c, F(rng.randint(-8, 8), rng.choice([1, 2, 4])), rng.choice(['lt', 'le']))

bad = []; counts = {}
for _ in range(N):
    x0 = F(1) + F(rng.randint(0, 3), 4); x1 = F(1) + F(rng.randint(0, 3), 4)
    base = ((x0, x0 + F(rng.randint(1, int((2 - x0)*4)), 4)),
            (x1, x1 + F(rng.randint(1, int((2 - x1)*4)), 4)))
    a = F(rng.randint(-4, 2), 2); b = a + F(rng.randint(1, 6), 2)
    rows = tuple(rrow() for _ in range(rng.randint(1, 4)))
    mode = rng.choice(['ALL_SOME', 'NO_PAIR'])
    try:
        cert = make_m8_certificate(FORM, base_axes=base, fiber_interval=(a, b), cells=CELL,
                                   constraints=rows, mode=mode, depth=rng.randint(0, 3))
    except Exception as ex:
        counts['producer_error'] = counts.get('producer_error', 0) + 1
        continue
    res = verify_m8_certificate(cert)
    key = (cert['claim'], res.accepted)
    counts[key] = counts.get(key, 0) + 1
    if not res.accepted or cert['claim'] == 'UNKNOWN':
        continue
    n = 12
    pts = [(base[0][0] + (base[0][1]-base[0][0])*F(i, n), base[1][0] + (base[1][1]-base[1][0])*F(j, n))
           for i in range(n) for j in range(n)]
    vals = [feasible(rows, p, a, b) for p in pts]
    if cert['claim'] == 'ALL_BASE_SOME_REAL_FIBER_PROVED' and not all(vals):
        bad.append(('all_some', base, (a, b), [r.record() for r in rows]))
    if cert['claim'] == 'ALL_BASE_NO_REAL_FIBER_PROVED' and any(vals):
        bad.append(('no_pair', base, (a, b), [r.record() for r in rows]))
print('M8 (claim, accepted) counts:', counts)
print('SOUNDNESS VIOLATIONS:', len(bad))
for x in bad[:5]:
    print(x)
