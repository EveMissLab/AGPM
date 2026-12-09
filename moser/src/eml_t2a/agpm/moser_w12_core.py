"""W12 untrusted producer: parameter-affine translations and exact cubic Bernstein gate.

Only a pinned W3 finite net is searched. This is not a geometric lower bound,
complete SO(2) optimization, general CAD, or Lean-checked universal theorem.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w10_core as w10, moser_w11_core as w11

SCHEMA = 'agpm-moser-w12-affine-translation-cubic-v1'
SCOPE = 'W11_PINNED_FINITE_NET_SE2_63_CELLS_AFFINE_TRANSLATION_CUBIC'
BRIDGE = 'POSITIVE_CAYLEY_DENOMINATOR_BERNSTEIN_CUBIC_WHOLE_REAL_INTERVAL'
PARENT_SHA = '039039daa13a4ada1dbadf1146e4d97de43044bed7f9b341df1b9c29655142dc'
PARENT_COMMIT = '7da5468ac8f4d4d137fae6960b0ad54685c947cc'
BASE_STEP, STEP = 87, 132
DEN = 65536
EPS = F(1, 2)
MAX_PATHS = 1089
MAX_DEPTH = 2
NEW_CELLS = ((F(-385,512), F(1,65536),1), (F(385,512), F(1,65536),1))
NOTE = ('Pinned 1089 three-vertex W3 overcover dictionary with 1/2 L-infinity '
        'support-error sufficient bound, 61 W11 Cayley cells and 2 new narrow '
        'SE2 cells. Each path has a rational translation affine in Cayley u '
        'over one selected closed interval. Full-interval cubic Bernstein '
        'control coefficients are rechecked independently. Finite catalog '
        'and bounded producer policy only. W3 continuum bridge is an analytic '
        'lemma, not Lean-checked; no optimal Moser, competitive upper-bound '
        'or catalog impossibility claim. M15 native checker not invoked.')


def cells():
    old=w11.intervals()
    if len(old)!=61 or any(hand!=1 for _,_,hand in old):
        raise AssertionError('W11 parent angle catalog changed')
    return old+NEW_CELLS


def cubic_coeffs(point,normal,left,right,a_left,a_right,limit):
    nx,ny=normal;x,y=point
    av=nx*x+ny*y; bv=ny*x-nx*y
    slope=(nx*(a_right[0]-a_left[0])+ny*(a_right[1]-a_left[1]))/(right-left)
    shift=nx*a_left[0]+ny*a_left[1]-slope*left+EPS*(abs(nx)+abs(ny))-limit
    return (av+shift,2*bv+slope,shift-av,slope)


def pval(coeffs,u):
    x=F(0)
    for a in reversed(coeffs):x=x*u+a
    return x


def pderiv(coeffs,u):
    return coeffs[1]+2*coeffs[2]*u+3*coeffs[3]*u*u


def bernstein_nonpositive(coeffs,left,right,depth=MAX_DEPTH):
    if left>=right or type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('invalid Bernstein interval/depth')
    h=right-left
    b0=pval(coeffs,left)
    b1=b0+h*pderiv(coeffs,left)/3
    b3=pval(coeffs,right)
    b2=b3-h*pderiv(coeffs,right)/3
    if max(b0,b1,b2,b3)<=0:return True
    if depth==0:return False
    mid=(left+right)/2
    return (bernstein_nonpositive(coeffs,left,mid,depth-1)
            and bernstein_nonpositive(coeffs,mid,right,depth-1))


def exact_projection(point,normal,u):
    nx,ny=normal;x,y=point
    av=nx*x+ny*y;bv=ny*x-nx*y
    return (av*(1-u*u)+2*bv*u)/(1+u*u)


def endpoint_bounds(path,normals,u):
    return tuple(max(exact_projection(v,n,u) for v in path)
                 +EPS*(abs(n[0])+abs(n[1])) for n in normals)


def find_placement(path,normals,rhs,options):
    for j,(center,rad,hand) in enumerate(options):
        if hand!=1 or rad<=0:continue
        left,right=center-rad,center+rad
        tr_left=w10.choose_translation(endpoint_bounds(path,normals,left),rhs)
        if tr_left is None:continue
        tr_right=w10.choose_translation(endpoint_bounds(path,normals,right),rhs)
        if tr_right is None:continue
        if all(bernstein_nonpositive(cubic_coeffs(p,n,left,right,tr_left,tr_right,h),left,right)
               for p in path for n,h in zip(normals,rhs)):
            return j,tr_left,tr_right
    return None


def solve(max_paths=MAX_PATHS):
    if type(max_paths) is not int or not 1<=max_paths<=MAX_PATHS:
        raise ValueError('bad W12 source path budget')
    paths=w10.dictionary()
    if len(paths)!=MAX_PATHS:raise AssertionError('W3 dictionary drift')
    options=cells();normals=w10.NORMALS
    rhs=tuple(x-F(STEP,DEN) for x in w10.SUPPORTS)
    polygon,area=w10.polygon(STEP)
    _,old_area=w10.polygon(BASE_STEP)
    records=[];used=[0]*len(options);dynamic=0
    for i,path in enumerate(paths[:max_paths]):
        found=find_placement(path,normals,rhs,options)
        if found is None:raise ValueError(f'W12 NO CERTIFICATE in 63 prescribed cells at path {i}')
        j,a,b=found
        records.append({'path_index':i,'angle_cell_index':j,
                        'translation_left':[str(v) for v in a],
                        'translation_right':[str(v) for v in b]})
        used[j]+=1
        if a!=b:dynamic+=1
    if area>=old_area:raise AssertionError('W12 area was not smaller')
    return {'polygon':polygon,'area':area,'old_area':old_area,
            'placements':records,'usage':used,'nonconstant':dynamic}
