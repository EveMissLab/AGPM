"""Hostile independent re-check of the Open Problem 6.7 claim (t* > 6.85 deg) for Z* in H_t.

Does not trust the Lean file's integer constants: rebuilds the outer triangle T_Q, the worm Z*, the Farkas
multipliers and every quadratic from first principles, then
  1. ties Lean's W0, W1, W2 and Htot to lambda_i * n_i and sum lambda_i h_i (one common positive scale),
  2. ties Lean's Vx, Vy to the worm (scale 3900, centred),
  3. re-derives each leaf quadratic and proves positivity on the REAL interval exactly (vertex/endpoint test),
  4. checks the charts cover t in [-1, 1] for all four (mu, sigma) classes, i.e. all of O(2),
  5. sweeps theta numerically: margin(theta) = sum_i lambda_i max_r n_i.R v_r - H must stay > 0,
  6. measures how far beyond 6.85 deg T_Q still contains H_t (strictness of t* > 6.85).
usage: python -I -B op67_independent.py MoserOpenProblem67.lean
"""
import math
import re
import sys
from fractions import Fraction as F

src = open(sys.argv[1], encoding='utf-8').read()
const = lambda name: int(re.search(rf'def {name} : Int := (-?\d+)', src).group(1))
W = [(const('W0x'), const('W0y')), (const('W1x'), const('W1y')), (const('W2x'), const('W2y'))]
Htot = const('Htot')
fin4 = lambda name: [int(x) for x in re.search(rf'def {name} : Fin 4 -> Int \| 0 => (-?\d+) \| 1 => (-?\d+) \| 2 => (-?\d+) \| 3 => (-?\d+)', src).groups()]
LVx, LVy = fin4('Vx'), fin4('Vy')

def cay(s):
    d = 1 + s * s
    return ((1 - s * s) / d, 2 * s / d)

n = [(F(0), F(-1)), cay(F(1351, 780)), cay(F(133, 820))]
h = [F(0), F(0), F(979667, 1000000)]
det = n[0][0] * n[1][1] - n[0][1] * n[1][0]
lam = [(-n[2][0] * n[1][1] + n[2][1] * n[1][0]) / det, (-n[0][0] * n[2][1] + n[0][1] * n[2][0]) / det, F(1)]
assert all(l > 0 for l in lam)
assert sum(l * v[0] for l, v in zip(lam, n)) == 0 and sum(l * v[1] for l, v in zip(lam, n)) == 0

# 1. W_i = kappa * lambda_i * n_i for ONE kappa > 0
kap = None
for Wi, li, ni in zip(W, lam, n):
    for c in (0, 1):
        if ni[c] != 0:
            k = F(Wi[c]) / (li * ni[c])
            kap = k if kap is None else kap
            assert k == kap, ('W not a common positive multiple of lambda*n', Wi)
        else:
            assert Wi[c] == 0
assert kap > 0
H_true = kap * 3900 * sum(l * hh for l, hh in zip(lam, h))
print(f'1. W_i = kappa*lambda_i*n_i with one kappa={float(kap):.6g} > 0: OK')
print(f'   Htot (Lean) = {Htot}; kappa*3900*sum(lambda h) = {float(H_true):.6f}; Htot - true = {float(Htot - H_true):+.6f}',
      '(conservative)' if Htot >= H_true else '(UNSOUND: too small)')

# 2. worm
s1, s2, c, s = F(11, 60), F(19, 30), F(16, 65), F(63, 65)
assert c * c + s * s == 1 and s1 + s2 + s1 == 1
v = [(F(0), F(0)), (s1, F(0)), (s1 + s2 * c, s2 * s), (2 * s1 + s2 * c, s2 * s)]
cx, cy = (v[0][0] + v[3][0]) / 2, (v[0][1] + v[3][1]) / 2
V = [((x - cx) * 3900, (y - cy) * 3900) for x, y in v]
assert [x for x, _ in V] == LVx and [y for _, y in V] == LVy, (V, LVx, LVy)
print('2. Lean Vx, Vy = Z* scaled by 3900 and centred; lengths 11/60, 19/30, 11/60, turn (16/65, 63/65): OK')

# 3. leaves
def coeffs(mu, sig, r):
    D = X = F(0)
    for Wi, ri in zip(W, r):
        vx, vy = V[ri][0], mu * V[ri][1]
        D += Wi[0] * vx + Wi[1] * vy
        X += Wi[1] * vx - Wi[0] * vy
    return sig * D - H_true, 2 * sig * X, -sig * D - H_true   # c0, c1, c2 with the EXACT H

def min_on(c0, c1, c2, a, b):
    vals = [c2 * a * a + c1 * a + c0, c2 * b * b + c1 * b + c0]
    if c2 > 0:
        t = -c1 / (2 * c2)
        if a < t < b: vals.append(c2 * t * t + c1 * t + c0)
    return min(vals)

charts = {}
for m in re.finditer(r'⟨(-?\d+), (-?\d+), (-?\d+), (-?\d+), (\d+), (\d), (\d), (\d)⟩', src):
    mu, sig, plo, phi, k, r0, r1, r2 = map(int, m.groups())
    charts.setdefault((mu, sig), []).append((F(plo, 2 ** k), F(phi, 2 ** k), (r0, r1, r2)))
worst = None; nleaf = 0
for key, ls in charts.items():
    pos = F(-1)
    for a, b, r in ls:
        assert a == pos and a < b; pos = b
        mn = min_on(*coeffs(*key, r), a, b); nleaf += 1
        assert mn > 0, ('leaf not positive', key, a, b, r)
        rel = mn / (1 + max(a * a, b * b))
        worst = rel if worst is None else min(worst, rel)
    assert pos == 1
assert set(charts) == {(1, 1), (1, -1), (-1, 1), (-1, -1)}
print(f'3-4. {nleaf} leaves positive on their real t-intervals with the exact H; each of the 4 (mu, sigma) classes covers t in [-1, 1]: OK')

# 5. numeric sweep of the exact necessary-and-sufficient fit condition (floats, sanity only)
nf = [(float(a), float(b)) for a, b in n]; lf = [float(x) for x in lam]; Hf = float(sum(l * hh for l, hh in zip(lam, h)))
vf = [(float(x) / 3900, float(y) / 3900) for x, y in V]
best = (9, None)
N = 400000
for mu in (1, -1):
    for i in range(N):
        th = 2 * math.pi * i / N; ct, st = math.cos(th), math.sin(th)
        pts = [(ct * x - st * mu * y, st * x + ct * mu * y) for x, y in vf]
        g = sum(l * max(a * px + b * py for px, py in pts) for l, (a, b) in zip(lf, nf)) - Hf
        if g < best[0]: best = (g, (mu, math.degrees(th)))
print(f'5. min over O(2) of [sum lambda_i max_r n_i.R v_r - H] = {best[0]:.6e} at mu={best[1][0]}, theta={best[1][1]:.4f} deg (>0 means Z* never fits in T_Q)')

# 6. containment slack
chi2 = 2 * math.atan(133 / 820); h2 = 979667 / 1000000
tmax = math.degrees(chi2 - math.acos(h2)); ok30 = math.cos(math.radians(30) - chi2) <= h2
print(f'6. T_Q contains H_t for t up to {tmax:.6f} deg (other vertex OK: {ok30}); chi2 = {math.degrees(chi2):.6f} deg')
