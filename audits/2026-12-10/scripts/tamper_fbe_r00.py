"""Auditor tamper test: does the FBE-R00 'exact' checker verify that the snapped curves
are unit-length (or congruent to the named curves)?  We shrink every snapped curve by
19/20 about the origin (so no curve has length 1 any more), recompute the hull and its
exact area with an auditor-written hull routine, and submit to moser_fbe_r00_checker.
usage: python tamper_fbe_r00.py <moser_dir>"""
import copy, json, sys
from fractions import Fraction as F
from pathlib import Path

root = Path(sys.argv[1]); sys.path.insert(0, str(root / 'src'))
from eml_t2a.agpm import moser_fbe_r00_checker as chk

rec = json.loads((root / 'evidence/AGPM_MOSER_FBE_R00_REFERENCE_REPLAY.json').read_text('utf-8'))
cert = rec['certificate']
print('original verdict:', chk.verify(cert).accepted)

def q(s): return F(s)
def fs(x): return f'{x.numerator}/{x.denominator}'
def hull(pts):
    pts = sorted(set(pts))
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo = []; up = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def try_scale(k):
    t = copy.deepcopy(cert); snap = t['exact_rationalized_snapshot']
    allp = []
    for cid, vl in snap['snapped_placed_curves'].items():
        nv = [[fs(q(x) * k), fs(q(y) * k)] for x, y in vl]
        snap['snapped_placed_curves'][cid] = nv
        allp += [(q(x), q(y)) for x, y in nv]
    h = hull(allp)
    # rotate to match checker's starting vertex convention if needed: try all rotations
    ref = chk._exact_hull(allp) if hasattr(chk, '_exact_hull') else h
    n = len(ref)
    area = sum((ref[i][0]*ref[(i+1)%n][1] - ref[i][1]*ref[(i+1)%n][0] for i in range(n)), F(0)) / 2
    snap['hull_vertices_exact'] = [[fs(x), fs(y)] for x, y in ref]
    snap['hull_vertex_count'] = n
    snap['hull_area_exact'] = fs(area)
    r = chk.verify(t)
    print(f'scale {k}: area={float(area):.6f} accepted={r.accepted} verdict={r.verdict} detail={r.detail[:120]}')

try_scale(F(19, 20))
try_scale(F(9, 10))
