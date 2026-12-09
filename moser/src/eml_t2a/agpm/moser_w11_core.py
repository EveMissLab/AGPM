"""W11 untrusted producer-side exact rational Cayley algebraic support model.

Covers W10's 32 inherited subcells plus 29 new rational Cayley centers.
The derivation uses an exact quadratic-sign calculus, consistent with the
univariate real-closed arithmetic used by AGPM-M15; this standalone W11
module does NOT import or claim validation by the M15 checker.
"""
from __future__ import annotations
from fractions import Fraction as Q
from math import isqrt
import json,hashlib
from . import moser_w10_core as w10

SCHEMA='agpm-moser-w11-exact-cayley-quadratic-v1'
SCOPE='W10_PINNED_SE2_FINITE_NET_ADDED_RATIONAL_CAYLEY_INTERVALS'
BRIDGE='POSITIVE_CAYLEY_DENOMINATOR_EXACT_QUADRATIC_WHOLE_INTERVAL'
PARENT_SHA='133130ae77d3a17adf0aed80e7e61395737c59923ee2122eb63ce1d8ccd39358'
PREVIOUS_STEP=57
STEP=87
NEXT=88
ANGLE_GRID_DEN=8
NEW_RADIUS=Q(1,16384)
NUM_PATHS=1089
NOTE=('All 1089 W3 rational paths; 32 inherited SE2 Cayley subcells and 29 '
      'additional SE2 rational centers in [-2,2], each with a positive closed '
      'parameter interval. For each path there is one fixed rational translation '
      'and one whole interval valid for a 1/2 Euclidean error tube. Polynomial '
      'nonpositivity is certified by a standalone exact quadratic rule; optional '
      'M15 cross-check is separate, not part of the trusted W11 parent. '
      'Next-step failure is for the prescribed rational outer-envelope '
      'feasibility procedure only, not actual motion infeasibility. No general '
      'SE2 impossibility, Moser optimum, competitive bound or Lean claim.')


def digest(value):
    s=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def intervals():
    inherited=w10.subcells()
    # Exactly 33 grid centers minus four already represented mother centers.
    extra=tuple((Q(k,ANGLE_GRID_DEN),NEW_RADIUS,1)
                for k in range(-16,17)
                if Q(k,ANGLE_GRID_DEN) not in w10.ANGLE_CENTERS)
    assert len(inherited)==32 and len(extra)==29
    return inherited+extra


def quadratic_range(a,b,c,left,right):
    if left>=right:raise ValueError('bad rational interval')
    vals=[a+b*left+c*left*left,a+b*right+c*right*right]
    if c:
        middle=-b/(2*c)
        if left<middle<right:vals.append(a+b*middle+c*middle*middle)
    return min(vals),max(vals)


def ceil_sqrt_rational(z, bits=32):
    if z<0 or type(bits) is not int or not 1<=bits<=48:
        raise ValueError('bad nonnegative squared amplitude')
    unit=1<<bits
    root=isqrt((z.numerator*unit*unit)//z.denominator)
    if Q(root*root,unit*unit)==z:return Q(root,unit)
    return Q(root+1,unit)


def rotation_projection_upper(a,b,left,right):
    """Rational upper bound on (a(1-u²)+2bu)/(1+u²).

    The exact derivative sign numerator is b(1-u²)-2au.
    A certified monotone interval attains its maximum at an endpoint;
    otherwise Cauchy-Schwarz gives a global radius sqrt(a²+b²), rounded up.
    """
    d_min,d_max=quadratic_range(b,-2*a,-b,left,right)
    f=lambda x:(a*(1-x*x)+2*b*x)/(1+x*x)
    if d_min>=0:return f(right)
    if d_max<=0:return f(left)
    return ceil_sqrt_rational(a*a+b*b)


def exact_polynomial_nonpositive(coeffs,left,right):
    """Complete exact rational ALL-u quadratic sign decision on closed interval."""
    return quadratic_range(*coeffs,left,right)[1]<=0


def proof_coefficients(point,normal,translation,rhs,epsilon):
    x,y=point; nx,ny=normal; tx,ty=translation
    a=nx*x+ny*y
    b=ny*x-nx*y
    c=nx*tx+ny*ty+epsilon*(abs(nx)+abs(ny))-rhs
    return (a+c,2*b,c-a)


def positive_quadratic_support(point,normal,translation,rhs,epsilon,cell):
    t,r,hand=cell
    if hand!=1 or r<=0:raise ValueError('SE2 cell only')
    return exact_polynomial_nonpositive(proof_coefficients(point,normal,translation,rhs,epsilon),t-r,t+r)


def prepared_projection_data():
    paths=w10.dictionary();cells=intervals();normals=w10.NORMALS
    distinct=tuple(sorted({v for path in paths for v in path}))
    index={p:i for i,p in enumerate(distinct)}
    eps=tuple(w10.EPS*(abs(x)+abs(y)) for x,y in normals)
    basis=[]
    for centre,r,_ in cells:
        l,h=centre-r,centre+r
        basis.append(tuple(tuple(rotation_projection_upper(nx*x+ny*y,ny*x-nx*y,l,h)
                                 for nx,ny in normals) for x,y in distinct))
    encoded=tuple(tuple(index[v] for v in path) for path in paths)
    return paths,cells,tuple(basis),encoded,eps


def projected_bounds(basis,ids,eps):
    return tuple(max(basis[v][k] for v in ids)+eps[k] for k in range(8))


def validate_placement(path,cell,translation,rhs):
    """Independent of bounding envelope: direct exact quadratic proof."""
    for p in path:
        for n,h in zip(w10.NORMALS,rhs):
            if not positive_quadratic_support(p,n,translation,h,w10.EPS,cell):
                return False
    return True


def solve(step=STEP,limit=NUM_PATHS,probe_next=True):
    if type(step) is not int or not 0<=step<=512:raise ValueError('invalid step')
    if type(limit) is not int or not 1<=limit<=NUM_PATHS:raise ValueError('invalid budget')
    if type(probe_next) is not bool or probe_next != (limit==NUM_PATHS):
        raise ValueError('probe-next only on exhausted finite dictionary')
    polygon,area=w10.polygon(step)
    paths,cells,basis,ids,eps=prepared_projection_data()
    rhs=tuple(h-Q(step,65536) for h in w10.SUPPORTS)
    out=[];usage=[0]*len(cells);minimal=None
    for i in range(limit):
        found=False
        for j,table in enumerate(basis):
            proj=projected_bounds(table,ids[i],eps)
            v=w10.choose_translation(proj,rhs)
            if v is None:continue
            if not validate_placement(paths[i],cells[j],v,rhs):
                raise AssertionError('producer envelope violated exact polynomial')
            sl=min(h-upper-w10.dot(n,v) for h,upper,n in zip(rhs,proj,w10.NORMALS))
            if sl<0:raise AssertionError('negative envelope slack')
            out.append({'path_index':i,'angle_cell_index':j,
                        'translation':[str(z) for z in v],
                        'envelope_min_slack_exact':str(sl)})
            usage[j]+=1
            minimal=sl if minimal is None else min(minimal,sl)
            found=True
            break
        if not found:raise ValueError(f'NO_CERTIFICATE_IN_FIXED_61_CELLS: {i}')
    first_gap=None
    if probe_next:
        after=tuple(h-Q(step+1,65536) for h in w10.SUPPORTS)
        for i in range(NUM_PATHS):
            if all(w10.choose_translation(projected_bounds(table,ids[i],eps),after) is None
                   for table in basis):
                first_gap=i
                break
    return {'polygon':polygon,'area':area,'placements':out,'usage':usage,
            'minimum_slack':minimal,'next_gap':first_gap}
