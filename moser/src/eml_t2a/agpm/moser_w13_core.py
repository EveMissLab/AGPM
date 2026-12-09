"""UNTRUSTED W13 producer-side finite-net search, one-knot piecewise-affine motion.

Each path gets one Cayley interval, three exact translation knots and two cubic
Bernstein certificates. All claims remain restricted to the pinned W3 net.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w10_core as w10, moser_w12_core as w12

SCHEMA='agpm-moser-w13-piecewise-cayley-v1'
SCOPE='PINNED_W12_SE2_FINITE_NET_ONE_KNOT_PIECEWISE_TRANSLATION'
BRIDGE='POSITIVE_CAYLEY_DENOMINATOR_TWO_CUBIC_BERNSTEIN_SEGMENTS'
PARENT_SHA='06f18183048aa27974efa341934897725568f46540b0bb87fc2902e28d5a7b0d'
PARENT_COMMIT='70dad4498e1d292c1a2ae76568273a7ed545ee94'
BASE_STEP=132
STEP=136
DEN=65536
RADIUS=F(1,1048576)
ADDED_CENTERS=(F(-385,512)-F(40,65536),F(385,512)+F(11,65536))
MAX_PATHS=1089
NOTE=('W12-pinned 1089 three-vertex W3 overcover dictionary with epsilon=1/2; '
      '63 inherited rational Cayley cells and two shifted narrow SE2 cells. '
      'Each path is certified on a chosen closed Cayley interval by continuous '
      'one-knot piecewise-affine translation, checked via two cubic Bernstein '
      'inequalities per point/facet. A finite budget is not exhaustion. '
      'W3 continuum approximation lemma is an analytic assumption not Lean-checked. '
      'No all-angle completeness, optimal Moser, new competitive bound, '
      'Lean kernel or native M15/M18 proof is claimed.')


def cells():
    prev=w12.cells()
    if len(prev)!=63 or any(hand!=1 for _,_,hand in prev):
        raise AssertionError('W12 source angle catalog changed')
    return prev+tuple((c,RADIUS,1) for c in ADDED_CENTERS)


def dot(a,b):return a[0]*b[0]+a[1]*b[1]


def centroid_translation(path,normals,rhs,u):
    """Return the centroid of exact feasible vertices of translation polytope.

    On the bounded 8-direction source normals, a nonempty polytope has a vertex.
    Empty return never proves geometric impossibility outside this source gate.
    """
    up=w12.endpoint_bounds(path,normals,u)
    limits=tuple(h-b for h,b in zip(rhs,up))
    vertices=set()
    for i,(ax,ay) in enumerate(normals):
        for j in range(i+1,len(normals)):
            bx,by=normals[j]
            det=ax*by-ay*bx
            if det==0:continue
            xy=((limits[i]*by-ay*limits[j])/det,
                (ax*limits[j]-limits[i]*bx)/det)
            if all(dot(n,xy)<=lim for n,lim in zip(normals,limits)):
                vertices.add(xy)
    if not vertices:return None
    ordered=sorted(vertices)
    return tuple(sum((v[k] for v in ordered),F(0))/len(ordered) for k in range(2))


def certify_path(path,cell,normals,rhs):
    t,r,hand=cell
    if hand!=1 or r<=0:return None
    u=(t-r,t,t+r)
    trans=tuple(centroid_translation(path,normals,rhs,x) for x in u)
    if any(v is None for v in trans):return None
    for j in range(2):
        a,b=trans[j],trans[j+1]
        lo,hi=u[j:j+2]
        for p in path:
            for n,h in zip(normals,rhs):
                if not w12.bernstein_nonpositive(
                     w12.cubic_coeffs(p,n,lo,hi,a,b,h),lo,hi,w12.MAX_DEPTH):
                    return None
    return trans


def solve(budget=MAX_PATHS):
    if type(budget) is not int or budget not in (40,1089):
        raise ValueError('W13 bounded source budget 40 or 1089')
    paths=w10.dictionary()
    if len(paths)!=1089:raise AssertionError('dictionary changed')
    options=cells()
    normals=w10.NORMALS
    rhs=tuple(h-F(STEP,DEN) for h in w10.SUPPORTS)
    polygon,area=w10.polygon(STEP)
    _,old_area=w10.polygon(BASE_STEP)
    if not (F(0)<area<old_area):raise AssertionError('no area reduction')
    placements=[];counts=[0]*len(options)
    nonconstant=0;with_new=0
    preferred=w12.solve(budget)['placements']
    for i,path in enumerate(paths[:budget]):
        # Prefer the already certified W12 angle when it survives the tighter K;
        # only then consult the two shifted critical cells and residual catalog.
        p=preferred[i]['angle_cell_index']
        order=list(dict.fromkeys([p,63,64]+list(range(63))))
        found=None
        for j in order:
            trans=certify_path(path,options[j],normals,rhs)
            if trans is not None:
                found=(j,trans);break
        if found is None:
            raise ValueError(f'no W13 certificate in declared 65-cell catalog at path {i}')
        j,tr=found
        placements.append({'path_index':i,'angle_cell_index':j,
                           'translation_knots':[[str(v) for v in a] for a in tr]})
        counts[j]+=1
        with_new+=int(j>=63)
        nonconstant+=int(len(set(tr))>1)
    return {'polygon':polygon,'area':area,'old_area':old_area,'placements':placements,
            'usage':counts,'new_count':with_new,'dynamic':nonconstant}
