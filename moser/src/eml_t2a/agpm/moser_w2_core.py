"""W2 source-level positive-radius tube specification for W1 affine families.

No assertion about all unit-length curves: a finite-net *lemma* and a finite-net
*exhaustion certificate* are distinct proof objects; only the first is present.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0
from . import moser_w1_core as w1

SCHEMA = 'agpm-moser-w2-robust-tube-v1'
SCOPE = 'ALL_DECLARED_AFFINE_FAMILIES_AND_EUCLIDEAN_SUP_NORM_TUBES_ONLY'
BRIDGE = 'EXACT_HALFSPACE_LINF_CLEARANCE_PLUS_ISOMETRIC_EUCLIDEAN_TUBE'
CLAIM = 'ROBUST_TUBES_OVER_DECLARED_FAMILIES_CERTIFIED'


def parse_plan(plan):
    if type(plan) is not dict or set(plan) != {'mesh_intervals','grid_step','normalized_start','dictionary_complete'}:
        raise ValueError('invalid approximation plan schema')
    n=plan['mesh_intervals']
    if type(n) is not int or not 1<=n<=4096:
        raise ValueError('invalid mesh count')
    step=w0.rational(plan['grid_step'])
    if step <= 0 or step > 1 or step.numerator != 1 or step.denominator>4096:
        raise ValueError('grid step must be a reciprocal integer in (0,1]')
    if plan['normalized_start'] != ['0','0'] or plan['dictionary_complete'] is not False:
        raise ValueError('W2 mesh is analytic-only: normalized origin and incomplete net required')
    return n,step,F(1,2*n)+step


def parse_source(source):
    if type(source) is not dict or set(source) != {'w1_source','container_polygon','family_tubes','approximation_plan'}:
        raise ValueError('invalid W2 source schema')
    base=source['w1_source']
    # Validates exact one-unit arc-length families and cells using W1 grammar.
    w1.source_geometry(base)
    outer=w0.polygon(source['container_polygon'])
    families=base['families']
    tubes=source['family_tubes']
    if type(tubes) is not list or len(tubes)!=len(families):
        raise ValueError('family tube count mismatch')
    result=[]
    for raw,entry in zip(families,tubes):
        if type(entry) is not dict or set(entry) != {'id','cell_radii'} or entry['id']!=raw['id']:
            raise ValueError('family tube identifiers/order mismatch')
        rs=entry['cell_radii']
        if type(rs) is not list or len(rs)!=len(raw['placement_cells']):
            raise ValueError('cell radius count mismatch')
        radii=tuple(w0.rational(v) for v in rs)
        if any(r<0 or r>1 for r in radii):
            raise ValueError('radius outside [0,1]')
        result.append((raw['id'],radii))
    plan=parse_plan(source['approximation_plan'])
    return outer,tuple(result),plan


def clearance(polygon, point):
    """Largest exact L-infinity radius safe around an individual point in K.

    For CCW edge (dx,dy), cross(edge,p-a)>=r(|dx|+|dy|).
    """
    values=[]
    for i,a in enumerate(polygon):
        b=polygon[(i+1)%len(polygon)]
        values.append(w0.cross(a,b,point)/(abs(b[0]-a[0])+abs(b[1]-a[1])))
    return min(values)


def contracted_halfplanes(polygon,radius):
    """Rational signed halfplanes for exact margin, producer-side only."""
    out=[]
    for i,(x,y) in enumerate(polygon):
        xx,yy=polygon[(i+1)%len(polygon)]
        dx,dy=xx-x,yy-y
        out.append((dy,-dx,dx*y-dy*x+radius*(abs(dx)+abs(dy))))
    return tuple(out)
