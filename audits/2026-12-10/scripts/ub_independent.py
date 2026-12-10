"""Hostile independent checker for a Keller-Section-4 upper-bound certificate (written separately from
verify_ub_certificate.py; shares no code with it).

  * contact directions: taken as exact integers from the Lean Geometry.lean of the same certificate (no floats),
    then checked: unit length, R_i in the OPEN right half-plane, L_j in the OPEN left half-plane, strict order,
    P-/P+ = (0,-1), P0 = (0,1) -- and compared with the float-regenerated list verify_ub_certificate.py uses;
  * polygon: vertices V_i as intersections of CONSECUTIVE side lines (Keller's V_1..V_4), each checked inside every
    half-plane, convexity, shoelace area, max squared distance;
  * Lemma 4.4 data: a_{j0}, a_{j1} > 0, h_j > 0, n_0, n_1 independent, h_0 = h_1 = 0;
  * tree: full walk -- every M node has exactly one child per escape alternative, every R node splits its integer
    rectangle exactly in two, the root is [0, kR] x [0, kL];
  * escape vectors: expansion of M n_i in the unique adjacent pair of directions (cone test by cross products,
    P+ used for the downward direction, P- never used);
  * leaves: B recomputed for EVERY leaf; full check (mu, nu >= 0, f assembled, sum f = 0, every set of Keller's
    four-stage family F(R) built from the paper's table, squared norm <= 1) on a random sample plus the lowest-B
    leaves.
usage: python -I -B ub_independent.py CERT.json.gz GEOMETRY.lean SAMPLE SEED
"""
import gzip
import json
import random
import re
import sys
from fractions import Fraction as F

cert_path, geo_path, SAMPLE, SEED = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
data = json.loads(gzip.open(cert_path).read())
geo = open(geo_path, encoding='utf-8').read()
kH = int(data['k_half'])
dirs = [(F(a, c), F(b, c)) for a, b, c in map(lambda t: tuple(map(int, t)), re.findall(r'\((-?\d+), (-?\d+), (\d+)\)', re.search(r'def contactDirs[^=]*:= \[(.*?)\]\n', geo).group(1)))]
nL = len(dirs); assert nL == 2 * kH + 3
PM, PP, P0 = 0, 1, kH + 2
R = lambda i: 1 + i            # R_1 .. R_kH
Lb = lambda j: kH + 2 + j      # L_1 .. L_kH
cross = lambda u, v: u[0] * v[1] - u[1] * v[0]
assert all(x * x + y * y == 1 for x, y in dirs)
assert dirs[PM] == dirs[PP] == (0, -1) and dirs[P0] == (0, 1)
assert all(dirs[R(i)][0] > 0 for i in range(1, kH + 1)) and all(dirs[Lb(j)][0] < 0 for j in range(1, kH + 1))
seq = [PP] + [R(i) for i in range(1, kH + 1)] + [P0] + [Lb(j) for j in range(1, kH + 1)]
assert all(cross(dirs[a], dirs[b]) > 0 for a, b in zip(seq, seq[1:] + seq[:1]))

# Optional cross-check only (no verification below depends on it): if the supplied verifier
# verify_ub_certificate.py is in the current directory, compare its float-regenerated direction list.
import importlib.util, os
same = 'not compared (verify_ub_certificate.py not in the current directory)'
if os.path.isfile('verify_ub_certificate.py'):
    spec = importlib.util.spec_from_file_location('v', 'verify_ub_certificate.py'); vmod = importlib.util.module_from_spec(spec); spec.loader.exec_module(vmod)
    same = vmod.build_contact_directions_pure(kH) == dirs
print(f'directions: {nL}, exact unit, half-planes and strict cyclic order OK; identical to verifier float-regenerated list: {same}')

def cay(s):
    d = 1 + s * s
    return ((1 - s * s) / d, 2 * s / d)

sig = [F(x) for x in data['sigmas']]; hs = [F(x) for x in data['hs']]
nrm = [cay(s) for s in sig]; m = len(nrm)
V = []
for i in range(m):
    a, b = nrm[i], nrm[(i + 1) % m]
    det = cross(a, b); assert det != 0
    V.append(((hs[i] * b[1] - a[1] * hs[(i + 1) % m]) / det, (a[0] * hs[(i + 1) % m] - hs[i] * b[0]) / det))
assert all(nrm[k][0] * x + nrm[k][1] * y <= hs[k] for x, y in V for k in range(m))
assert all(cross((V[(i + 1) % m][0] - V[i][0], V[(i + 1) % m][1] - V[i][1]), (V[(i + 2) % m][0] - V[(i + 1) % m][0], V[(i + 2) % m][1] - V[(i + 1) % m][1])) > 0 for i in range(m))
area = abs(sum(cross(V[i], V[(i + 1) % m]) for i in range(m))) / 2
diam2 = max((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p in V for q in V)
assert area == F(data['area_exact']) and diam2 > 1
print(f'polygon: {m} consecutive vertices inside all sides, convex, area = {float(area):.12f} (= certificate), diam^2 = {float(diam2):.8f} > 1')

assert hs[0] == 0 and hs[1] == 0 and cross(nrm[0], nrm[1]) != 0
coef = []
for j in range(2, m):
    det = cross(nrm[0], nrm[1])
    a0 = cross(nrm[1], nrm[j]) / det; a1 = cross(nrm[j], nrm[0]) / det   # solves a0 n0 + a1 n1 = -n_j
    assert a0 * nrm[0][0] + a1 * nrm[1][0] == -nrm[j][0] and a0 * nrm[0][1] + a1 * nrm[1][1] == -nrm[j][1]
    assert a0 > 0 and a1 > 0 and hs[j] > 0
    coef.append((j, a0, a1))
print(f'Lemma 4.4: h0 = h1 = 0, n0, n1 independent, a_j0, a_j1 > 0 and h_j > 0 for j = {[c[0] for c in coef]}')

ring = [PP] + [R(i) for i in range(1, kH + 1)] + [P0] + [Lb(j) for j in range(1, kH + 1)]
def expand(u):
    for idx in ring:
        if dirs[idx] == u: return [(idx, F(1))]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        da, db = dirs[a], dirs[b]
        if cross(da, u) >= 0 and cross(u, db) >= 0:     # u in the closed cone between adjacent da, db
            det = cross(da, db)
            ka, kb = cross(u, db) / det, cross(da, u) / det
            assert ka >= 0 and kb >= 0 and ka * da[0] + kb * db[0] == u[0] and ka * da[1] + kb * db[1] == u[1]
            return [(a, ka), (b, kb)]
    raise AssertionError('no cone')
esc_cache = {}
def escapes(s_str, mu):
    key = (s_str, mu)
    if key not in esc_cache:
        c, s = cay(F(s_str)); assert mu in (1, -1)
        M = ((c, -mu * s), (s, mu * c))
        assert M[0][0] ** 2 + M[1][0] ** 2 == 1 and M[0][1] ** 2 + M[1][1] ** 2 == 1 and M[0][0] * M[0][1] + M[1][0] * M[1][1] == 0
        ex = [expand((M[0][0] * n[0] + M[0][1] * n[1], M[1][0] * n[0] + M[1][1] * n[1])) for n in nrm]
        alts = []
        for j, a0, a1 in coef:
            g = {}
            for w, terms in ((a0, ex[0]), (a1, ex[1]), (F(1), ex[j])):
                for lam, k in terms:
                    gx, gy = g.get(lam, (F(0), F(0)))
                    g[lam] = (gx + w * k * dirs[lam][0], gy + w * k * dirs[lam][1])
            alts.append((g, hs[j]))
        esc_cache[key] = alts
    return esc_cache[key]

def family(plo, phi, qlo, qhi):
    fam = set()
    for a in range(qlo + 1, kH + 1):
        for b in range(a, kH + 1): fam.add(frozenset(Lb(x) for x in range(a, b + 1)))
    for j in range(1, qhi + 2): fam.add(frozenset([PM] + [Lb(x) for x in range(j, kH + 1)]))
    for s in range(plo, kH + 1): fam.add(frozenset([PP] + [R(x) for x in range(1, s + 1)]))
    for a in range(0, phi + 1):
        for b in range(a + 1, phi + 1): fam.add(frozenset(R(x) for x in range(a + 1, b + 1)))
    return fam

leaves = []; nodes = 0
def walk(node, rect, path):
    global nodes
    nodes += 1
    tag = node[0]
    if tag == 'M':
        alts = escapes(*node[1]); assert len(node[2]) == len(alts)
        for ch, alt in zip(node[2], alts): walk(ch, rect, path + [alt])
    elif tag == 'R':
        assert tuple(node[1]) == rect
        plo, phi, qlo, qhi = rect
        if len(node) == 6: r1, r2, c1, c2 = tuple(node[2]), tuple(node[3]), node[4], node[5]
        else:
            c1, c2 = node[2], node[3]
            if phi - plo >= qhi - qlo: mid = (plo + phi) // 2; r1, r2 = (plo, mid, qlo, qhi), (mid + 1, phi, qlo, qhi)
            else: mid = (qlo + qhi) // 2; r1, r2 = (plo, phi, qlo, mid), (plo, phi, mid + 1, qhi)
        cells = lambda r: {(p, q) for p in range(r[0], r[1] + 1) for q in range(r[2], r[3] + 1)}
        A, B, C = cells(rect), cells(r1), cells(r2)
        assert B and C and not (B & C) and (B | C) == A, ('bad split', rect, r1, r2)
        walk(c1, r1, path); walk(c2, r2, path)
    elif tag == 'L':
        assert tuple(node[1]) == rect
        leaves.append((node, rect, path))
    else: raise AssertionError(tag)
walk(data['tree'], (0, kH, 0, kH), [])
assert len(leaves) == data['total_leaves'] and nodes == data['total_nodes']

def Bof(node, path):
    B = F(0)
    for k, q in node[3]:
        q = F(q); assert q >= 0 and 0 <= int(k) < len(path); B += q * path[int(k)][1]
    return B
Bs = [Bof(n, p) for n, _, p in leaves]
assert all(B == F(n[2]) for B, (n, _, _) in zip(Bs, leaves)) and min(Bs) >= 1
print(f'tree: {nodes} nodes, {len(leaves)} leaves, exhaustive splits from [0,{kH}]^2, every M node branches on all {len(coef)} alternatives; B recomputed for all leaves, min B = {float(min(Bs)):.10f}')

def full(i):
    node, rect, path = leaves[i]
    f = {}
    def add(lam, x, y):
        a, b = f.get(lam, (F(0), F(0))); f[lam] = (a + x, b + y)
    for k, q in node[3]:
        q = F(q)
        for lam, (gx, gy) in path[int(k)][0].items(): add(lam, q * gx, q * gy)
    for (lam, eta), q in node[4]:
        q = F(q); assert q >= 0
        if (lam, eta) == (-1, -1): add(PP, q, 0); add(PM, -q, 0)        # x(P+) - x(P-) >= 0
        else:
            assert 0 <= lam < nL and 0 <= eta < nL and lam != eta
            ux, uy = dirs[lam]; add(lam, q * ux, q * uy); add(eta, -q * ux, -q * uy)   # u_lam . (P_lam - P_eta) >= 0
    assert sum(v[0] for v in f.values()) == 0 and sum(v[1] for v in f.values()) == 0
    for I in family(*rect):
        sx = sum(f.get(l, (0, 0))[0] for l in I); sy = sum(f.get(l, (0, 0))[1] for l in I)
        assert sx * sx + sy * sy <= 1, ('prefix norm', i, sorted(I))
rnd = random.Random(SEED)
pick = set(rnd.sample(range(len(leaves)), min(SAMPLE, len(leaves))))
pick |= set(sorted(range(len(leaves)), key=lambda i: Bs[i])[:25])
for i in sorted(pick): full(i)
print(f'leaves fully re-checked (random sample seed {SEED} + 25 lowest-B): {len(pick)} -- all pass')
