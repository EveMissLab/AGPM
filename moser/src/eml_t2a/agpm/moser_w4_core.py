"""W4 source-side exact finite dictionary + per-path rational Euclidean isometries.

No global optimum claim. The finite mesh-to-continuum inference is a separate
mathematical lemma, not established by sampling or hash equality alone.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0
from . import moser_w3_core as w3

SCHEMA='agpm-moser-w4-motion-cover-v1'
SCOPE='FINITE_GRID_PATHWISE_EXISTENTIAL_RATIONAL_E2_SE2_CERTIFICATES'
BRIDGE='FINITE_NET_EXHAUSTION_CHORD_ROUNDING_WITH_PATHWISE_RIGID_TUBES'
SE2='SE2_ONLY'
E2='E2_ALLOWED'
MAX_ROTATIONS=32


def read_source(raw):
    names={'id','container_polygon','mesh_intervals','grid_step','path_budget',
           'curve_class','tube_metric','orientation_policy','rotations'}
    if type(raw) is not dict or set(raw)!=names:
        raise ValueError('W4 source exact keys required')
    if type(raw['id']) is not str or not w0._NAME.fullmatch(raw['id']):
        raise ValueError('bad W4 id')
    poly=w0.polygon(raw['container_polygon'])
    if len(poly)!=4:
        raise ValueError('W4 requires an axis-aligned rectangle')
    xl,yb=poly[0];xr,yr=poly[2]
    if poly != ((xl,yb),(xr,yb),(xr,yr),(xl,yr)):
        raise ValueError('rectangle vertices must be canonical CCW corners')
    n=raw['mesh_intervals'];budget=raw['path_budget']
    if type(n) is not int or not 1<=n<=3:
        raise ValueError('W4 mesh_intervals must be in 1..3')
    q=w0.rational(raw['grid_step'])
    if q.numerator!=1 or not 2<=q.denominator<=8:
        raise ValueError('W4 grid step must be 1/m, 2<=m<=8')
    if type(budget) is not int or not 1<=budget<=w3.MAX_PATHS:
        raise ValueError('W4 path budget out of range')
    if raw['curve_class']!=w3.CURVE_CLASS or raw['tube_metric']!=w3.TUBE_METRIC:
        raise ValueError('W4 source theorem signature changed')
    policy=raw['orientation_policy']
    if policy not in (SE2,E2):
        raise ValueError('unsupported orientation policy')
    catalog=raw['rotations']
    if type(catalog) is not list or not 1<=len(catalog)<=MAX_ROTATIONS:
        raise ValueError('invalid finite motion catalog')
    rotations=[]
    for r in catalog:
        if type(r) is not dict or set(r)!={'cos','sin','handedness'}:
            raise ValueError('non-canonical rotation record')
        c,s=w0.rational(r['cos']),w0.rational(r['sin'])
        e=r['handedness']
        if type(e) is not int or e not in (-1,1) or c*c+s*s!=1:
            raise ValueError('non-isometric rational rotation')
        if policy==SE2 and e!=1:
            raise ValueError('reflection not allowed in SE2_ONLY')
        if (c,s,e) in rotations:
            raise ValueError('duplicate catalog orientation')
        rotations.append((c,s,e))
    return poly,n,q,budget,policy,tuple(rotations)


def placement(path,rotation,poly,r):
    """Canonical translation: align bbox centers; test eroded rectangle exactly."""
    c,s,e=rotation
    pts=tuple((c*x-e*s*y,s*x+e*c*y) for x,y in path)
    xx=tuple(x for x,_ in pts);yy=tuple(y for _,y in pts)
    tx=(poly[0][0]+poly[2][0]-min(xx)-max(xx))/2
    ty=(poly[0][1]+poly[2][1]-min(yy)-max(yy))/2
    shifted=tuple((x+tx,y+ty) for x,y in pts)
    inside=all(poly[0][0]+r<=x<=poly[2][0]-r and
               poly[0][1]+r<=y<=poly[2][1]-r for x,y in shifted)
    return (tx,ty,shifted) if inside else None


def choose(path,rotations,poly,r):
    for j,rot in enumerate(rotations):
        m=placement(path,rot,poly,r)
        if m is not None:
            return j,m
    return None
