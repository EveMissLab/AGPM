"""W14 untrusted producer core: necessary quantization-liftability screen.

The screen is NEVER a sufficient inverse-lift test. It removes only rounded
paths that cannot come from a 1-Lipschitz source at the declared sample times.
"""
from __future__ import annotations
from fractions import Fraction as Q
from . import moser_w10_core as w10, moser_w13_core as w13, moser_w12_core as w12

SCHEMA='agpm-moser-w14-lipschitz-liftability-v1'
SCOPE='W13_PINNED_LIPSCHITZ_NECESSARY_LIFTABILITY_AND_SE2_FINITE_NET'
BRIDGE='EXACT_QUANTIZATION_BOX_SEPARATION_PLUS_PIECEWISE_CUBIC_BERNSTEIN'
PARENT_REPLAY_SHA='a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1'
PARENT_MAIN_SHA='19b2477367244c4fa2577d9d78b9c68312f284223c0f3bdec0bb29b6324f80db'
PARENT_COMMIT='a353d35ab13e9291b42d47f71c6a8689de27991d'
TARGET_STEP=2048
PARENT_STEP=136
DEN=65536
QSTEP=Q(1,4)
N=2
PAIRS=((0,1),(0,2),(1,2))
NOTE=('Exact necessary Lipschitz liftability: source samples at 0,1/2,1, '
      'initial sample exactly origin; each later sample is inside a closed '
      'coordinate q/2 quantization square around its rounded vertex. '
      'A pair of squares separated farther than the 1-Lipschitz travel '
      'budget cannot be a rounded source path. This removes only provably '
      'unliftable members of the original W3 overcover, not all unliftables. '
      'Every retained path gets a whole-interval exact SE2 translation '
      'certificate at erosion 2048/65536. The W3 chord-rounding bridge is '
      'an analytic hypothesis carried from W3, not Lean-checked. '
      'No global optimality, competitive new upper bound, complete '
      'liftability decision, all-angle search, or external CAD claim.')


def separation(path,i,j):
    """Squared minimum distance between closed quantization squares.

    Origin sample i=0 has no rounding uncertainty. For i,j>0, each square
    has half width q/2, giving total coordinate tolerance q.
    """
    if (i,j) not in PAIRS:raise ValueError('unsupported sample pair')
    tol=QSTEP/2 if i==0 else QSTEP
    dx=max(Q(0),abs(path[i][0]-path[j][0])-tol)
    dy=max(Q(0),abs(path[i][1]-path[j][1])-tol)
    return dx,dy,dx*dx+dy*dy,Q((j-i)**2,N*N)


def classify(path):
    for i,j in PAIRS:
        dx,dy,d2,allow=separation(path,i,j)
        if d2>allow:
            return {'pair':[i,j], 'dx':str(dx),'dy':str(dy),
                    'distance_squared':str(d2),'allowed_squared':str(allow)}
    return None


def net():
    paths=w10.dictionary()
    if len(paths)!=1089:raise AssertionError('W3 net changed')
    kept=[]; pruned=[]
    for i,path in enumerate(paths):
        witness=classify(path)
        if witness is None:kept.append(i)
        else:pruned.append({'path_index':i,**witness})
    if len(kept)!=725 or len(pruned)!=364:
        raise AssertionError('W14 necessary liftability filter changed')
    return paths,kept,pruned


def motion_for(path,cell,steps,rhs):
    t,r,hand=cell
    if hand!=1 or r<=0 or steps not in (2,4):return None
    times=tuple(t-r+2*r*Q(i,steps) for i in range(steps+1))
    translations=tuple(w13.centroid_translation(path,w10.NORMALS,rhs,u) for u in times)
    if any(v is None for v in translations):return None
    for i in range(steps):
        l,h=times[i:i+2]
        for point in path:
            for n,limit in zip(w10.NORMALS,rhs):
                poly=w12.cubic_coeffs(point,n,l,h,translations[i],translations[i+1],limit)
                if not w12.bernstein_nonpositive(poly,l,h,depth=2):return None
    return translations


def compute(parent, budget):
    paths,kept,pruned=net()
    cells=w13.cells()
    if len(cells)!=65:raise ValueError('W13 angle catalog changed')
    p,area=w10.polygon(TARGET_STEP)
    _,old_area=w10.polygon(PARENT_STEP)
    rhs=tuple(x-Q(TARGET_STEP,DEN) for x in w10.SUPPORTS)
    if not Q(0)<area<old_area:raise AssertionError('not strict improvement')
    selection=parent['placements']
    if len(selection)!=1089:raise ValueError('W13 parent paths missing')
    records=[];count=[0]*65;multi=0;dynamic=0;fallback=0
    for rank,idx in enumerate(kept[:budget]):
        preferred=selection[idx]['angle_cell_index']
        segments=4 if rank<16 else 2
        found=None
        for j in dict.fromkeys((preferred,)+tuple(range(65))):
            move=motion_for(paths[idx],cells[j],segments,rhs)
            if move is not None:
                found=j,move;break
        if found is None:raise RuntimeError(f'W14 no valid placement at retained path {idx}')
        j,knots=found
        records.append({'path_index':idx,'angle_cell_index':j,'segments':segments,
                        'translation_knots':[[str(a),str(b)] for a,b in knots]})
        count[j]+=1;multi+=int(segments==4);dynamic+=int(len(set(knots))>1)
        fallback+=int(j!=preferred)
    return dict(polygon=p,area=area,old_area=old_area,paths=paths,kept=kept,
                pruned=pruned,placements=records,counts=count,multi=multi,dynamic=dynamic,
                fallback=fallback)
