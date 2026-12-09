"""AGPM-Moser W16 -- UNTRUSTED producer-side closed-cell sample lifts.

Every path not excluded by W14/W15 obtains exact rational z1,z2 inside
CLOSED coordinate rounding squares with two squared chord lengths <= 1/4.
Do not equate closed-square incidence with a fixed deterministic tie-break.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w10_core as w10
from . import moser_w14_core as w14
from . import moser_w15_core as w15

SCHEMA = 'agpm-moser-w16-closed-liftability-v1'
SCOPE = 'W15_PINNED_TWO_STEP_CLOSED_QUANTIZATION_SOURCE_FIBER'
PARENT_SHA = '0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
PARENT_COMMIT = '9e64fad1888f9cbed5219621ba77566cb9970314'
OLD_AREA = '103114548886277081952852569/28134997093449142307389440'
GRID = F(1,128)
FALLBACK_GRID = F(1,32)
HALFBOX = F(1,8)
MAX_D2 = F(1,4)
NOTE = ('Complete exact source-fiber classification ONLY for W3 n=2 q=1/4 '
        'under set-valued CLOSED nearest-coordinate rounding: 364 W14 pairwise '
        'exclusions, 48 W15 quadratic-dual exclusions, 677 constructive rational '
        'source sample lifts. Unit-arclength curve existence follows from an '
        'explicit two-leg length-1/2 detour lemma. Closed-square boundary ties '
        'are not valid for every unspecified deterministic rounding convention. '
        'No new area gain, general Moser optimum, native CAD, Lean proof or '
        'independent W15 placement replay is claimed by this receipt.')


def source_partition():
    paths=w10.dictionary()
    if len(paths)!=1089:raise ValueError('W3 dictionary changed')
    pair_rejected=[];dual_rejected=[];kept=[]
    for i,p in enumerate(paths):
        if w14.classify(p) is not None:pair_rejected.append(i)
        elif w15.dual_min(p)>F(5,16):dual_rejected.append(i)
        else:kept.append(i)
    if (len(pair_rejected),len(dual_rejected),len(kept))!=(364,48,677):
        raise ValueError('W15 source partition changed')
    return paths,pair_rejected,dual_rejected,kept


def grid_axis(center, step, interior=False):
    divisions=int(F(1,4)/step)
    return tuple(center-HALFBOX+step*k for k in range(1 if interior else 0,
                        divisions if interior else divisions+1))


def witness(path):
    """Prefer a strict-interior 1/128 rational witness, then closed fallback.

    Failing this finite strict search DOES NOT prove that no strict witness
    exists with a different denominator or an arbitrary real coordinate.
    """
    c1,c2=path[1],path[2]
    # Strict quantization cell, speed inequalities can still attain equality.
    xs=grid_axis(c1[0],GRID,True)
    ys=grid_axis(c1[1],GRID,True)
    xlow,xhigh=c2[0]-HALFBOX+GRID,c2[0]+HALFBOX-GRID
    ylow,yhigh=c2[1]-HALFBOX+GRID,c2[1]+HALFBOX-GRID
    for x in xs:
        u=min(xhigh,max(xlow,x))
        dx=(u-x)**2
        for y in ys:
            if x*x+y*y>MAX_D2:continue
            v=min(yhigh,max(ylow,y))
            if dx+(v-y)**2<=MAX_D2:
                return (x,y),(u,v)
    # Constructive proof of the CLOSED-RELAXATION source relation.
    xlow,xhigh=c2[0]-HALFBOX,c2[0]+HALFBOX
    ylow,yhigh=c2[1]-HALFBOX,c2[1]+HALFBOX
    for x in grid_axis(c1[0],FALLBACK_GRID):
        u=min(xhigh,max(xlow,x))
        dx=(u-x)**2
        for y in grid_axis(c1[1],FALLBACK_GRID):
            if x*x+y*y>MAX_D2:continue
            v=min(yhigh,max(ylow,y))
            if dx+(v-y)**2<=MAX_D2:
                return (x,y),(u,v)
    return None


def row(index,path,z1,z2):
    b=any(abs(z1[j]-path[1][j])==HALFBOX or abs(z2[j]-path[2][j])==HALFBOX for j in range(2))
    d01=sum(x*x for x in z1)
    d12=sum((z2[j]-z1[j])**2 for j in range(2))
    return {'path_index':index,'sample_at_half':[str(x) for x in z1],
            'sample_at_one':[str(x) for x in z2],
            'first_squared_distance':str(d01),'second_squared_distance':str(d12),
            'closed_square_boundary_used':b}


def build(budget):
    if type(budget) is not int or budget not in (40,677):
        raise ValueError('W16 only supports 40 or 677 source witness budget')
    paths,pair,dual,kept=source_partition()
    out=[]
    for idx in kept[:budget]:
        pair_of_samples=witness(paths[idx])
        if pair_of_samples is None:
            raise RuntimeError('not all W15 kept source paths have a rational lift: '+str(idx))
        out.append(row(idx,paths[idx],*pair_of_samples))
    return {'pair_rejected':pair,'dual_rejected':dual,'kept':kept,
            'witnesses':out,'boundary_witnesses':sum(z['closed_square_boundary_used'] for z in out)}
