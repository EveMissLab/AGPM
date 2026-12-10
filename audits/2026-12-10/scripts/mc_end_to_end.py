"""Auditor-written END-TO-END falsification test of the W-line bridge.

For a random unit-length curve gamma (start translated to 0):
  1. sample gamma(0), gamma(1/2), gamma(1); quantize to nearest 1/4 grid (ties up)
  2. look up the dictionary path index (W3 order, independently enumerated here)
  3. take the certified pose for that path:
       - W15 container: W15 placement (angle cell [t-r,t+r], piecewise-affine translation)
       - W20 container: the W20 reroute pose for the 12 rerouted paths, else the W15 pose
  4. pick several u in the certified cell, apply R_u and a(u) to EVERY point of gamma
     (dense resampling), and record the minimum facet slack of the container.
A negative slack anywhere would falsify the claimed cover. Float64; tolerance 1e-12.
usage: python mc_end_to_end.py <evidence_dir> <n_curves> <seed>
"""
import json, math, random, sys
from fractions import Fraction as F
from pathlib import Path

EV = Path(sys.argv[1]); NCURVES = int(sys.argv[2]); SEED = int(sys.argv[3])
rng = random.Random(SEED)

def fr(s): return float(F(s))

# --- dictionary (independent enumeration, W3 order) ---
paths = []
q = F(1, 4)
for ix1 in range(-2, 3):
    for iy1 in range(-2, 3):
        for ix2 in range(-4, 5):
            for iy2 in range(-4, 5):
                if abs(ix2 - ix1) <= 3 and abs(iy2 - iy1) <= 3:
                    paths.append(((0, 0), (ix1, iy1), (ix2, iy2)))
assert len(paths) == 1089
index = {p: k for k, p in enumerate(paths)}

w15 = json.loads((EV / 'AGPM_MOSER_W15_REFERENCE_REPLAY.json').read_text('utf-8'))['profiles'][0]['certificate']
w20 = json.loads((EV / 'AGPM_MOSER_W20_REFERENCE_REPLAY.json').read_text('utf-8'))['profiles'][0]['certificate']
cells = [(F(t), F(r), h) for t, r, h in w15['angle_cells']]
place = {row['path_index']: row for row in w15['placements']}
reroute = {row['path_index']: row for row in w20['rerouted_paths']}

def facets(poly):
    P = [(fr(x), fr(y)) for x, y in poly]
    out = []
    n = len(P)
    for i in range(n):
        (ax, ay), (bx, by) = P[i], P[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        out.append((dy / L, -dx / L, (dy * ax - dx * ay) / L))  # outward unit normal, rhs
    return out

F15 = facets(w15['polygon']); F20 = facets(w20['new_polygon'])

def rot(u):
    d = 1 + u * u
    return (1 - u * u) / d, 2 * u / d

def w15_pose(k, u):
    row = place[k]; t, r, h = cells[row['angle_cell_index']]
    lo, hi = float(t - r), float(t + r)
    knots = [(fr(x), fr(y)) for x, y in row['translation_knots']]
    segs = row['segments']
    s = (u - lo) / (hi - lo) * segs
    j = min(int(s), segs - 1); lam = s - j
    tx = (1 - lam) * knots[j][0] + lam * knots[j + 1][0]
    ty = (1 - lam) * knots[j][1] + lam * knots[j + 1][1]
    return rot(u), (tx, ty)

def w15_us(k):
    t, r, h = cells[place[k]['angle_cell_index']]
    lo, hi = float(t - r), float(t + r)
    return [lo, hi, (lo + hi) / 2, lo + rng.random() * (hi - lo)]

def min_slack(pts, cs, tr, FS):
    c, s = cs; tx, ty = tr
    m = float('inf')
    for x, y in pts:
        X = c * x - s * y + tx; Y = s * x + c * y + ty
        for nx, ny, h in FS:
            v = h - (nx * X + ny * Y)
            if v < m: m = v
    return m

def quant(v):
    return math.floor(v * 4 + 0.5)

# --- random unit-length curves ---
def random_curve():
    kind = rng.choice(['walk', 'walk', 'polyline', 'arc', 'segment', 'zigzag', 'closed'])
    if kind == 'segment':
        a = rng.random() * 2 * math.pi
        segs = [(1.0, a)]
    elif kind == 'arc':
        a0 = rng.random() * 2 * math.pi; turn = rng.uniform(-2 * math.pi, 2 * math.pi)
        n = 64; segs = [(1 / n, a0 + turn * (i + 0.5) / n) for i in range(n)]
    elif kind == 'closed':
        m = rng.randint(3, 12); a0 = rng.random() * 2 * math.pi
        segs = [(1 / m, a0 + 2 * math.pi * i / m) for i in range(m)]
    elif kind == 'zigzag':
        m = rng.randint(2, 20); a0 = rng.random() * 2 * math.pi; w = rng.uniform(0.2, 3.0)
        segs = [(1 / m, a0 + (w if i % 2 else -w)) for i in range(m)]
    elif kind == 'polyline':
        m = rng.randint(2, 6); ls = [rng.random() for _ in range(m)]; S = sum(ls)
        segs = [(l / S, rng.random() * 2 * math.pi) for l in ls]
    else:
        m = rng.randint(10, 120); a = rng.random() * 2 * math.pi; sig = rng.uniform(0.0, 1.5)
        segs = []
        for _ in range(m):
            a += rng.gauss(0, sig); segs.append((1 / m, a))
    # dense resample by arclength
    pts = [(0.0, 0.0)]; x = y = 0.0
    for L, a in segs:
        k = max(1, int(L * 400))
        for i in range(k):
            x += L / k * math.cos(a); y += L / k * math.sin(a); pts.append((x, y))
    return kind, pts

def at(pts, t):
    i = round(t * (len(pts) - 1)); return pts[i]

worst15 = worst20 = float('inf'); kinds = {}
neg15 = neg20 = 0
# sanity: dictionary paths themselves (pad 1/2 L1 under W15)
for trial in range(NCURVES):
    kind, pts = random_curve()
    # arclength param is uniform in index because sub-steps have equal length per segment;
    # recompute samples by true arclength to be safe
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = cum[-1]
    def sample(s):
        target = s * tot
        lo, hi = 0, len(cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cum[mid] < target: lo = mid + 1
            else: hi = mid
        return pts[lo]
    p1 = sample(0.5); p2 = sample(1.0)
    key = ((0, 0), (quant(p1[0]), quant(p1[1])), (quant(p2[0]), quant(p2[1])))
    k = index.get(key)
    if k is None or k not in place:
        raise SystemExit(f'FALSIFIED: curve quantizes to path {key} index {k} not in retained set')
    for u in w15_us(k):
        cs, tr = w15_pose(k, u)
        m = min_slack(pts, cs, tr, F15); worst15 = min(worst15, m); neg15 += m < -1e-12
    if k in reroute:
        row = reroute[k]; cs = rot(fr(row['new_cayley_t_exact'])); tr = tuple(fr(z) for z in row['translation_exact'])
        m = min_slack(pts, cs, tr, F20); worst20 = min(worst20, m); neg20 += m < -1e-12
    else:
        for u in w15_us(k):
            cs, tr = w15_pose(k, u)
            m = min_slack(pts, cs, tr, F20); worst20 = min(worst20, m); neg20 += m < -1e-12
    kinds[kind] = kinds.get(kind, 0) + 1
print(json.dumps({'curves': NCURVES, 'seed': SEED, 'kinds': kinds,
                  'w15_min_slack': worst15, 'w15_violations': neg15,
                  'w20_min_slack': worst20, 'w20_violations': neg20,
                  'w15_area': float(F(w15['area_exact'])), 'w20_area': float(F(w20['new_area_exact']))}, indent=1))
