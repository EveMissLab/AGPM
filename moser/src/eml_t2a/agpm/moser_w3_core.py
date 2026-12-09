"""AGPM-Moser W3 source/producer-side exact finite lattice dictionary.

Finite dictionary D(n,q) is a conservative *superset* of rounded samples
of arclength-parametrized length-one curves starting at (0,0).  Its elements
are not assumed to have length exactly one; that is intentional.
No claim of an optimal Moser constant or of a competitive area bound.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0

SCHEMA='agpm-moser-w3-finite-net-v1'
SCOPE='BOUNDED_FINITE_LATTICE_NET_WITH_OPTIONAL_COARSE_GLOBAL_INCLUSION'
BRIDGE='ARCLENGTH_LIPSCHITZ_ROUNDING_CHORD_ERROR_PLUS_CONVEX_LINF_MARGIN'
CURVE_CLASS='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ'
PLACEMENT='IDENTITY_IN_SE2_TRANSLATION_OF_START_TO_ORIGIN'
TUBE_METRIC='EUCLIDEAN_SUP_BOUNDED_BY_LINF_HALFSPACE_MARGIN'
MAX_PATHS=20000


def read_source(source):
    if type(source) is not dict or set(source)!={'id','container_polygon','mesh_intervals','grid_step','path_budget','curve_class','placement','tube_metric'}:
        raise ValueError('invalid W3 source schema')
    case_id=source['id']
    if type(case_id) is not str or w0._NAME.fullmatch(case_id) is None:
        raise ValueError('invalid case identifier')
    poly=w0.polygon(source['container_polygon'])
    n=source['mesh_intervals']
    if type(n) is not int or not 1<=n<=3:
        raise ValueError('W3 bounded mesh supports 1..3 intervals')
    q=w0.rational(source['grid_step'])
    if q.numerator!=1 or not 2<=q.denominator<=8:
        raise ValueError('W3 grid must be a reciprocal integer 1/m, m=2..8')
    budget=source['path_budget']
    if type(budget) is not int or not 1<=budget<=MAX_PATHS:
        raise ValueError('W3 path budget out of range')
    if source['curve_class'] != CURVE_CLASS or source['placement'] != PLACEMENT or source['tube_metric'] != TUBE_METRIC:
        raise ValueError('W3 source changed its theorem and motion semantics')
    return poly,n,q,budget


def grid_dictionary(n:int,q:F):
    """Exact deterministic exhaustive superset, lexicographic stage order.

    v_0=(0,0), v_i in qZ^2, |v_i|_inf <= i/n+q/2,
    |v_i-v_(i-1)|_inf <= 1/n+q. Bounded by MAX_PATHS.
    """
    if type(n) is not int or not 1<=n<=3 or type(q) is not F or q.numerator!=1 or not 2<=q.denominator<=8:
        raise ValueError('unsupported mesh/dictionary scale')
    trajectories=[((F(0),F(0)),)]
    h=F(1,n)
    for i in range(1,n+1):
        radius=F(i,n)+q/2
        kmax=int(radius//q)
        candidates=tuple((q*a,q*b) for a in range(-kmax,kmax+1) for b in range(-kmax,kmax+1))
        nxt=[]
        for path in trajectories:
            prev=path[-1]
            for p in candidates:
                if max(abs(p[0]-prev[0]),abs(p[1]-prev[1])) <= h+q:
                    nxt.append(path+(p,))
                    if len(nxt)>MAX_PATHS:
                        raise ValueError('finite exhaustive grid exceeds W3 execution budget')
        trajectories=nxt
    return tuple(trajectories)


def path_records(paths):
    return [[list(map(str,point)) for point in path] for path in paths]


def points_in_prefix(paths,count):
    if type(count) is not int or not 0<=count<=len(paths):raise ValueError('bad count')
    return tuple(sorted({p for path in paths[:count] for p in path}))


def clearance(polygon, point):
    return min(w0.cross(a,polygon[(i+1)%len(polygon)],point)/
               (abs(polygon[(i+1)%len(polygon)][0]-a[0])+abs(polygon[(i+1)%len(polygon)][1]-a[1]))
               for i,a in enumerate(polygon))


def margin_halfplanes(polygon,radius):
    """Every vertex is checked in K eroded by the L-inf ball of radius r."""
    out=[]
    for i,(x,y) in enumerate(polygon):
        x2,y2=polygon[(i+1)%len(polygon)]
        dx,dy=x2-x,y2-y
        out.append((dy,-dx,dx*y-dy*x+radius*(abs(dx)+abs(dy))))
    return tuple(out)
