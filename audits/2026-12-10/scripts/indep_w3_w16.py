"""Independent (auditor-written) cross-check of the W3 dictionary size and the
W14/W15/W16 source-fiber classification (364 + 48 excluded, 677 liftable).

Dictionary: v0=0, v_i in (1/4 Z)^2, |v_i|_inf <= i/2 + 1/8, |v_i - v_{i-1}|_inf <= 3/4.
Fiber (closed set-valued rounding): exists z1 in Q(v1), z2 in Q(v2) (closed squares of
half-width 1/8) with |z1|_2 <= 1/2 and |z2 - z1|_2 <= 1/2.

Feasibility is decided numerically (numpy, float64) by minimising
  g(z1) = max(|z1| - 1/2, dist(z1, Q(v2)) - 1/2)
over a fine grid of z1 in Q(v1) (this is a convex function of z1, so the grid min is
within Lipschitz*grid-step of the true min). Paths with |min| below the resolution are
reported as borderline. This is an auditor sanity check, not a certificate."""
import itertools
import numpy as np
from fractions import Fraction as F

q = F(1, 4)
pts1 = [(F(a, 4), F(b, 4)) for a in range(-2, 3) for b in range(-2, 3)]
pts2 = [(F(a, 4), F(b, 4)) for a in range(-4, 5) for b in range(-4, 5)]
paths = [((F(0), F(0)), p1, p2) for p1 in pts1 for p2 in pts2
         if abs(p2[0] - p1[0]) <= F(3, 4) and abs(p2[1] - p1[1]) <= F(3, 4)]
print('dictionary size', len(paths))

N = 401  # grid per axis on the 1/4-wide square (step 1/1600)
s = np.linspace(-1 / 8, 1 / 8, N)
X, Y = np.meshgrid(s, s, indexing='ij')
step = 0.25 / (N - 1)
lip = 1.0  # g is 1-Lipschitz in z1 (both terms are)
tol = lip * step * np.sqrt(2) / 2

feas = infeas = border = 0
for _, p1, p2 in paths:
    z1x = X + float(p1[0]); z1y = Y + float(p1[1])
    r = np.hypot(z1x, z1y) - 0.5
    dx = np.maximum(np.abs(z1x - float(p2[0])) - 1 / 8, 0.0)
    dy = np.maximum(np.abs(z1y - float(p2[1])) - 1 / 8, 0.0)
    d = np.hypot(dx, dy) - 0.5
    g = np.maximum(r, d).min()
    if g <= 0:
        feas += 1
    elif g > tol + 1e-12:
        infeas += 1
    else:
        border += 1
print('feasible(grid witness)', feas, 'infeasible(margin>grid tol)', infeas, 'borderline', border)
