"""AGPM x Moser W5: exact polygon + continuum Cayley rotation interval producer-side geometry.

No float inputs.  All interval endpoints are Fractions.  This is *not* a
universal optimizer; finite dictionary exhaustion remains a separate gate.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0
from . import moser_w3_core as w3

SCHEMA = 'agpm-moser-w5-convex-polygon-cayley-interval-v1'
SCOPE = 'BOUNDED_RATIONAL_CONVEX_POLYGON_FINITE_NET_CAYLEY_ROTATION_INTERVALS'
BRIDGE = 'W3_CHORD_ROUNDING_PLUS_EXACT_CAYLEY_INTERVAL_HALFPLANE_EROSION'
NOTE = ('Exact Cayley intervals certify every real t within each selected cell, '
        'not all SO(2) angles. AGPM-M1 witnesses certify cell midpoints only; '
        'the separate rational interval checker certifies whole cells. '
        'W3 chord-rounding analytic lemma remains outside Lean. '
        'No optimum, competitive new bound, or catalog-impossibility claim.')
MAX_CELLS = 32


def read_source(raw):
    keys={'id','container_polygon','mesh_intervals','grid_step','path_budget',
          'curve_class','tube_metric','orientation_policy','angle_cells'}
    if type(raw) is not dict or set(raw)!=keys:
        raise ValueError('W5 source exact fields required')
    if type(raw['id']) is not str or not w0._NAME.fullmatch(raw['id']):
        raise ValueError('bad case id')
    poly=w0.polygon(raw['container_polygon'])
    n=raw['mesh_intervals']; budget=raw['path_budget']
    if type(n) is not int or not 1<=n<=3:
        raise ValueError('W5 bounded mesh intervals out of range')
    q=w0.rational(raw['grid_step'])
    if q.numerator!=1 or not 2<=q.denominator<=8:
        raise ValueError('W5 grid step requires 1/m for 2<=m<=8')
    if type(budget) is not int or not 1<=budget<=w3.MAX_PATHS:
        raise ValueError('W5 path budget invalid')
    if raw['curve_class']!=w3.CURVE_CLASS or raw['tube_metric']!=w3.TUBE_METRIC:
        raise ValueError('W3 curve/error signature changed')
    policy=raw['orientation_policy']
    if policy not in ('SE2_ONLY','E2_ALLOWED'):
        raise ValueError('orientation policy invalid')
    records=raw['angle_cells']
    if type(records) is not list or not 1<=len(records)<=MAX_CELLS:
        raise ValueError('angle catalog length invalid')
    cells=[]
    for rec in records:
        if type(rec) is not dict or set(rec)!={'half_angle_center','half_angle_radius','handedness'}:
            raise ValueError('angle cell shape invalid')
        t=w0.rational(rec['half_angle_center']); h=w0.rational(rec['half_angle_radius'])
        e=rec['handedness']
        if h<=0 or h>F(1,64) or t-h < -2 or t+h > 2:
            raise ValueError('angle cell outside permitted closed rational domain')
        if type(e) is not int or e not in (-1,1) or (e==-1 and policy=='SE2_ONLY'):
            raise ValueError('invalid orientation group or handedness')
        if (t,h,e) in cells:
            raise ValueError('duplicate rotation cell')
        cells.append((t,h,e))
    return poly,n,q,budget,policy,tuple(cells)


def add(a,b):return (a[0]+b[0],a[1]+b[1])
def subtract(a,b):return (a[0]-b[1],a[1]-b[0])
def scale(a,k):return tuple(sorted((k*a[0],k*a[1])))
def quotient(a,b):
    if b[0]<=0:raise ValueError('interval denominator must be positive')
    corners=(a[0]/b[0],a[0]/b[1],a[1]/b[0],a[1]/b[1])
    return min(corners),max(corners)


def trig_interval(t,h):
    """Sound exact rational enclosures of cos(2 arctan(u)), sin(2 arctan(u))."""
    lo=t-h; hi=t+h
    u2lo=F(0) if lo<=0<=hi else min(lo*lo,hi*hi)
    u2hi=max(lo*lo,hi*hi)
    den=(1+u2lo,1+u2hi)
    return (quotient((1-u2hi,1-u2lo),den),
            quotient((2*lo,2*hi),den))


def midpoint_rotation(t):
    return (1-t*t)/(1+t*t),2*t/(1+t*t)


def rotate_point_interval(p,cI,sI,hand):
    x,y=p
    return (subtract(scale(cI,x),scale(sI,hand*y)),
            add(scale(sI,x),scale(cI,hand*y)))


def centered_translation(path,poly,t,hand):
    c,s=midpoint_rotation(t)
    moved=[(c*x-hand*s*y,s*x+hand*c*y) for x,y in path]
    px=[x for x,y in poly];py=[y for x,y in poly]
    xx=[x for x,y in moved]; yy=[y for x,y in moved]
    return ((min(px)+max(px)-min(xx)-max(xx))/2,
            (min(py)+max(py)-min(yy)-max(yy))/2),tuple(moved)


def certified_interval_placement(path,cell,poly,epsilon):
    """Return data iff *every* real parameter in the closed cell fits.

    Translation is fixed and canonical at the midpoint; no existential
    choice may change as the angle parameter varies within one cell.
    """
    t,h,hand=cell
    (tx,ty),rotated=centered_translation(path,poly,t,hand)
    cosI,sinI=trig_interval(t,h)
    maximum=None
    for p in path:
        xi,yi=rotate_point_interval(p,cosI,sinI,hand)
        xi=add(xi,(tx,tx));yi=add(yi,(ty,ty))
        for a,b,bias in w3.margin_halfplanes(poly,epsilon):
            upper=(add(add(scale(xi,a),scale(yi,b)),(bias,bias)))[1]
            if maximum is None or upper>maximum: maximum=upper
            if upper>0:return None
    midpoints=tuple((x+tx,y+ty) for x,y in rotated)
    return (tx,ty,midpoints,maximum)


def choose(path,cells,poly,epsilon):
    for i,cell in enumerate(cells):
        answer=certified_interval_placement(path,cell,poly,epsilon)
        if answer is not None:return i,answer
    return None
