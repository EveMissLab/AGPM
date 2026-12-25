#!/usr/bin/env python3
"""Turn an escape-tree certificate (JSON, optionally gzipped) into the Lean modules
of MoserWorm/UpperBound/Fast/Generated.

    python3 generate.py CERT OUTDIR

This program is not trusted. It only rounds rational multipliers to integers and
prints data; every inequality, direction and placement is rechecked by the Lean kernel.
"""
import gzip, json, math, os, sys
from fractions import Fraction as F
from math import lcm
from multiprocessing import Pool

CERT, OUT = sys.argv[1], sys.argv[2]
LEAVES_PER_THEOREM, LEAVES_PER_MODULE, PLACEMENTS_PER_THEOREM = 700, 1100, 33
BM = BN = 40                                   # precision of the integer multipliers

# ---------------------------------------------------------------- exact geometry
def unit(t):
    e = 1 + t * t
    return ((1 - t * t) / e, 2 * t / e)

def contact_directions(k):
    """Certificate order: F-, F+, R1..Rk, C, L1..Lk."""
    right = [unit(F(math.tan(math.radians(-90 + 180 * j / (k + 1)) / 2)).limit_denominator(500))
             for j in range(1, k + 1)]
    return [(F(0), F(-1))] * 2 + right + [(F(0), F(1))] + [(-u[0], u[1]) for u in reversed(right)]

def expand(u, dirs):
    """Write u as a nonnegative combination of one or two adjacent directions."""
    cyc = range(1, len(dirs))
    for i in cyc:
        if dirs[i] == u:
            return [(i, F(1))]
    for i in cyc:
        j = i + 1 if i + 1 < len(dirs) else 1
        a, b = dirs[i], dirs[j]
        det = a[0] * b[1] - a[1] * b[0]
        if det > 0:
            x, y = (u[0] * b[1] - u[1] * b[0]) / det, (a[0] * u[1] - a[1] * u[0]) / det
            if x >= 0 and y >= 0:
                return [(l, c) for l, c in ((i, x), (j, y)) if c > 0]
    raise ValueError(u)

raw = open(CERT, 'rb').read()
cert = json.loads(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
normals = [unit(F(s)) for s in cert['sigmas']]
offsets = [F(h) for h in cert['hs']]
k = int(cert['k_half'])
dirs = contact_directions(k)
NLAB = 2 * k + 3

def lab(i):
    """Certificate label order to Lean order F-, F+, C, R1..Rk, L1..Lk."""
    return i if i < 2 or i > k + 2 else (2 if i == k + 2 else i + 1)

W = [None] * NLAB
for i, u in enumerate(dirs):
    W[lab(i)] = u

n = normals
det = n[0][0] * n[1][1] - n[0][1] * n[1][0]
rays = [((-n[j][0] * n[1][1] + n[j][1] * n[1][0]) / det,
         (-n[0][0] * n[j][1] + n[0][1] * n[j][0]) / det) for j in (2, 3)]

placements = {}
stack = [cert['tree']]
while stack:
    x = stack.pop()
    if x[0] == 'M':
        placements.setdefault(tuple(x[1]), len(placements)); stack += reversed(x[2])
    elif x[0] == 'R':
        stack += reversed(x[-2:])
N = len(placements)

rows = []                                      # rows[m][r] = (merged coefficients, offset, sides)
for s, mu in placements:
    c, t = unit(F(s)); mu = int(mu)
    image = [expand((c * u[0] - mu * t * u[1], t * u[0] + mu * c * u[1]), dirs) for u in n]
    pair = []
    for r in (0, 1):
        g, sides = {}, []
        for side, lam in ((0, rays[r][0]), (1, rays[r][1]), (2 + r, F(1))):
            sides.append([(lab(i), lam * x) for i, x in image[side]])
            for l, x in sides[-1]:
                q = g.get(l, (F(0), F(0)))
                g[l] = (q[0] + x * W[l][0], q[1] + x * W[l][1])
        pair.append((g, offsets[2 + r], sides))
    rows.append(pair)

den = [[lcm(h.denominator, *(z.denominator for q in g.values() for z in q)) for g, h, _ in pair]
       for pair in rows]
K = max(e.bit_length() for p in den for e in p) + BM + 4
D = 1 << K                                     # common denominator of all forces
NZ = 1 << (K - BN)
rowscale = [[e * max(1, round(F(D, e << BM))) for e in p] for p in den]
IR = [[(sorted((l, int(q[0] * e), int(q[1] * e)) for l, q in g.items() if q != (0, 0)), int(h * e))
       for (g, h, _), e in zip(pair, es)] for pair, es in zip(rows, rowscale)]
IW, dirscale = [], []
for u in W:
    e = lcm(u[0].denominator, u[1].denominator); e *= max(1, D // (e << BN))
    IW.append((int(u[0] * e), int(u[1] * e))); dirscale.append(F(e, D))

# ---------------------------------------------------------------- leaves
def accept(es, ss, n0, rect):
    """The integer test that the Lean checker performs."""
    acc, bound = {}, 0
    def add(l, x, y):
        q = acc.get(l, (0, 0)); acc[l] = (q[0] + x, q[1] + y)
    for _, mult, m, r in es:
        g, h = IR[m][r]; bound += mult * h
        for l, x, y in g: add(l, mult * x, mult * y)
    for a, b, mult in ss:
        x, y = IW[a]; add(a, mult * x, mult * y); add(b, -mult * x, -mult * y)
    add(1, n0 * NZ, 0); add(0, -n0 * NZ, 0)
    pre = [(0, 0)]
    for l in range(NLAB):
        q = acc.get(l, (0, 0)); pre.append((pre[-1][0] + q[0], pre[-1][1] + q[1]))
    pl, ph, ql, qh = rect; f = acc.get(0, (0, 0)); c = acc.get(2, (0, 0))
    near = lambda p, q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 <= D * D
    A, B = set(pre[3 + k + ql:NLAB + 1]), set(pre[3:4 + ph])
    return (bound >= D and all(near(p, q) for S in (A, B) for p in S for q in S)
            and all(near(p, f) for p in pre[3 + k:4 + k + qh])
            and all(near(p, (f[0] + c[0], f[1] + c[1])) for p in pre[3 + pl:4 + k]))

def leaf_token(node, path, rect):
    es = []
    for i, q in node[3]:
        m, r = path[int(i)]; es.append((len(path) - 1 - int(i), F(q) * D / rowscale[m][r], m, r))
    ss, n0 = [], F(0)
    for (a, b), q in node[4]:
        a, b, q = int(a), int(b), F(q)
        if a == -1: n0 += q * D
        elif q: ss.append((lab(a), lab(b), q / dirscale[lab(a)]))
    for t in (F(1), *(1 + s * F(1, 10 ** p) for s, p in ((-1, 10), (-1, 9), (-1, 8), (1, 10), (1, 9)))):
        e = [(i, round(q * t), m, r) for i, q, m, r in es]; e = [x for x in e if x[1]]
        s = [(a, b, round(q * t)) for a, b, q in ss]; s = [x for x in s if x[2]]
        z = round(n0 * t / NZ)
        if accept(e, s, z, rect):
            break
    else:
        raise ValueError('rounding failed')
    word = shift = 0
    for val, bits in ([(len(e), 3), (len(s), 6), (z, 50)]
                      + [x for i, mult, _, _ in e for x in ((i, 5), (mult, 46))]
                      + [x for a, b, mult in s for x in ((a, 7), (b, 7), (mult, 50))]):
        assert 0 <= val < 1 << bits
        word |= val << shift; shift += bits
    return word << 2

def tokens(node, rect, path):
    out, stack = [], [(node, rect, path)]
    while stack:
        x, R, p = stack.pop()
        if x[0] == 'M':
            m = placements[tuple(x[1])]; out.append(4 * m + 1)
            stack += [(x[2][1], R, p + [(m, 1)]), (x[2][0], R, p + [(m, 0)])]
        elif x[0] == 'R':
            a, b = tuple(x[2]), tuple(x[3]); stack += [(x[5], b, p), (x[4], a, p)]
            out.append(4 * a[1] + 2 if a[1] != R[1] else 4 * a[3] + 3)
        else:
            out.append(leaf_token(x, p, R))
    return out

# ---------------------------------------------------------------- the tree above the subtrees
size, stack = {}, [(cert['tree'], False)]
while stack:
    x, done = stack.pop(); ch = x[2] if x[0] == 'M' else [] if x[0] == 'L' else x[-2:]
    if done: size[id(x)] = (x[0] == 'L') + sum(size[id(c)] for c in ch)
    else: stack.append((x, True)); stack += [(c, False) for c in ch]

show_path = lambda p: "[" + ", ".join(f"(pr {m}).{r + 1}" for m, r in reversed(p)) + "]"
goal = lambda p, R: f"Good L {show_path(p)} {R[0]} {R[1]} {R[2]} {R[3]}"
subtrees, skeleton = [], []
def build(x, R, p):
    if size[id(x)] <= LEAVES_PER_THEOREM:
        subtrees.append((x, R, p)); return f"g{len(subtrees) - 1}"
    if x[0] == 'M':
        m = placements[tuple(x[1])]
        a, b = (build(x[2][r], R, p + [(m, r)]) for r in (0, 1))
        term = f"Good.place (prOK {m} (by norm_num)) {a} {b}"
    else:
        r1, r2 = tuple(x[2]), tuple(x[3]); a, b = build(x[4], r1, p), build(x[5], r2, p)
        term = f"Good.splitP {r1[1]} {a} {b}" if r1[1] != R[1] else f"Good.splitQ {r1[3]} {a} {b}"
    skeleton.append(f"theorem s{len(skeleton)} : {goal(p, R)} :=\n  {term}\n")
    return f"s{len(skeleton) - 1}"

def subtree_tokens(i):
    return tokens(*subtrees[i])

# ---------------------------------------------------------------- Lean output
q = lambda x: str(x) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
v2 = lambda u: f"({q(u[0])}, {q(u[1])})"
sp = lambda x: (x, 0) if x >= 0 else (0, -x)
OPTS = "set_option maxRecDepth 1000000\nset_option linter.all false\n\nnoncomputable section\nnamespace MoserWorm.UpperBound.Fast.Generated\n"
HC, H, END = OPTS + "\n", OPTS + "open Certificate\n\n", "\nend MoserWorm.UpperBound.Fast.Generated\n"

def trie(xs, f):
    def go(sel):
        return f"(.node {f(xs[sel[0]])} {go(sel[1::2])} {go(sel[2::2])})" if sel else ".nil"
    return go(list(range(len(xs))))

def show_row(m, r):
    """The unmerged six-entry row (two entries per side of the ray)."""
    _, h, sides = rows[m][r]; e = rowscale[m][r]; s = ".nil"; ents = []
    for ps in sides:
        for l, x in ps + ([(ps[0][0], F(0))] if len(ps) == 1 else []):
            a, b = x * W[l][0] * e, x * W[l][1] * e
            assert a.denominator == b.denominator == 1; ents.append((l, *sp(int(a)), *sp(int(b))))
    for x in reversed(ents): s = "(.cons %d %d %d %d %d %s)" % (*x, s)
    return f"⟨{s}, {h * e}⟩"

def write(name, text):
    with open(os.path.join(OUT, name + '.lean'), 'w') as f: f.write(text)

I = "import MoserWorm.UpperBound."
if __name__ == '__main__':
    root = build(cert['tree'], (0, k, 0, k), [])
    os.makedirs(OUT, exist_ok=True)
    modules, cur, total = [], [], 0
    for i, (x, _, _) in enumerate(subtrees):
        if cur and total + size[id(x)] > LEAVES_PER_MODULE: modules.append(cur); cur, total = [], 0
        cur.append(i); total += size[id(x)]
    modules.append(cur)

    write('Data', I + "Fast.Checker\n\n/-! Integer tables of the certificate. Generated; rechecked by the kernel. -/\n\n" + HC +
      f"/-- Scaled contact directions, by label. -/\ndef dirT : Trie (Nat × Nat × Nat × Nat) := {trie(IW, lambda u: '(%d, %d, %d, %d)' % (*sp(u[0]), *sp(u[1])))}\n\n"
      f"/-- Scaled escape rows, by placement. -/\ndef escT : Trie (IRow × IRow) := {trie(list(range(N)), lambda m: '(' + show_row(m, 0) + ', ' + show_row(m, 1) + ')')}\n\n"
      f"def tab : Tab := ⟨{D}, {D * D}, {NZ}, {N}, dirT, escT⟩\n\n"
      "/-- The two escape rows of a placement. -/\ndef pr (m : Nat) : IRow × IRow := tab.esc.get (⟨.nil, 0⟩, ⟨.nil, 0⟩) m\n" + END)
    spec = [(F(s), int(mu) == -1) for s, mu in placements]
    write('Labels', I + "Fast.Generated.Data\n" + I + "Certificate.Spec\n\n/-! Exact rational directions and placements of the certificate. -/\n\n" + H +
      f"/-- The {NLAB} contact directions. -/\ndef L : LabelTables where\n  kR := {k}\n  kL := {k}\n  right := #[{', '.join(v2(u) for u in W[3:3 + k])}]\n  left := #[{', '.join(v2(u) for u in W[3 + k:])}]\n\n"
      f"/-- Half-angle parameters `(a - b) / d` and mirror flags of the placements. -/\ndef specs : Trie (Nat × Nat × Nat × Bool) := {trie(spec, lambda u: '(%d, %d, %d, %s)' % (*sp(u[0].numerator), u[0].denominator, str(u[1]).lower()))}\n\n"
      "/-- The exact orthogonal matrix of a placement. -/\ndef mat (m : Nat) : QMat :=\n  let s := specs.get (0, 0, 1, false) m\n  let u := unitFromHalftan (((s.1 : ℚ) - s.2.1) / s.2.2.1)\n  if s.2.2.2 then ((u.1, u.2), (u.2, -u.1)) else ((u.1, -u.2), (u.2, u.1))\n" + END)
    B = PLACEMENTS_PER_THEOREM
    blocks = [(a, min(B, N - a)) for a in range(0, N, B)]
    for j in range(2):
        write(f'Rows{j}', I + "Fast.Tree\n" + I + "Fast.Generated.Labels\n\n" + H +
          "\n".join(f"theorem r{i} : (List.range' {a} {c}).all (fun m => plCheck tab.dir (mat m) (pr m)) = true := by decide +kernel"
                    for i, (a, c) in enumerate(blocks) if i % 2 == j) + "\n" + END)
    write('Header', I + "Fast.Generated.Rows0\n" + I + "Fast.Generated.Rows1\n\n" + H + f"""theorem labels : labelsOK L = true := by decide +kernel

theorem dirs0 : (List.range {NLAB}).all (fun d => dirCheck L d (tab.dir.get (0, 0, 0, 0) d) &&
    decide (qnorm2 (L.normalOf d) = 1)) = true := by decide +kernel

theorem dirsOK : DirsOK L tab := by
  have h := List.all_eq_true.mp dirs0
  simp only [List.mem_range, Bool.and_eq_true, decide_eq_true_eq] at h
  exact ⟨by decide +kernel, by decide +kernel, fun d hd => dirCheck_sound (h d hd).1, fun d hd => (h d hd).2⟩

theorem prOK (m : ℕ) (hm : m < {N}) : PlOK L (pr m) := by
  have key : ∀ a c : ℕ, (List.range' a c).all (fun m => plCheck tab.dir (mat m) (pr m)) = true →
      a ≤ m → m < a + c → PlOK L (pr m) := fun a c h h1 h2 =>
    plCheck_sound rfl dirsOK (List.all_eq_true.mp h m (List.mem_range'_1.mpr ⟨h1, h2⟩))
""" + "\n".join(f"  by_cases h{i} : m < {a + c}\n  · exact key {a} {c} r{i} (by omega) (by omega)" for i, (a, c) in enumerate(blocks)) + """
  omega

theorem tabOK : TabOK L tab where
  toDirsOK := dirsOK
  kR := rfl
  kL := rfl
  esc := fun m hm => prOK m hm
""" + END)
    with Pool() as pool:
        toks = pool.map(subtree_tokens, range(len(subtrees)), chunksize=4)
    for j, ix in enumerate(modules):
        s = I + "Fast.Generated.Data\n\n" + HC
        for i in ix:
            x, R, p = subtrees[i]
            s += (f"def t{i} : List Nat := [{', '.join(map(str, toks[i]))}]\n\n/-- {size[id(x)]} leaves. -/\n"
                  f"theorem c{i} : run tab t{i} (.cons {show_path(p)} {R[0]} {R[1]} {R[2]} {R[3]} .nil) = true := by decide +kernel\n\n")
        write(f'C{j:03d}', s + END)
    write('Assembly', "".join(I + f"Fast.Generated.C{j:03d}\n" for j in range(len(modules))) + I +
      "Fast.Generated.Header\n\n/-! The escape tree above the kernel-checked subtrees. -/\n\n" + H +
      "".join(f"theorem g{i} : {goal(p, R)} := run_good tabOK c{i}\n" for i, (_, R, p) in enumerate(subtrees)) +
      "\n" + "\n".join(skeleton) + f"\ntheorem root : Good L [] 0 {k} 0 {k} := {root}\n" + END)
    print(f"{size[id(cert['tree'])]} leaves, {len(subtrees)} subtrees, {len(modules)} modules, {N} placements")
