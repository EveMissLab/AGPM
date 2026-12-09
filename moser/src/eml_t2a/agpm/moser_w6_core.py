"""AGPM x Moser W6: exact homothetic area search on pinned W5 SE(2) corpus.

A finite catalog test failure never proves geometric non-placeability.  No
floating-point inputs, no new Moser optimum or literature bound claim.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w5_core as w5
from . import moser_w3_core as w3
from . import moser_w0_core as w0

SCHEMA = 'agpm-moser-w6-dyadic-area-threshold-v1'
SCOPE = 'PINNED_W5_OCTAGON_FIXED_CAYLEY_CATALOG_SE2_DYADIC_SCALE'
BRIDGE = 'W5_EXHAUSTIVE_INTERVAL_MOTION_PLUS_MONOTONE_CENTERED_CONVEX_HOMOTHETY'
BASE_SOURCE_SHA = '48aaaa380703d8ad8023c18b3eb3496101c80202974538cc708feb33209061da'
NOTE = ('Only a dyadic scale threshold within one pinned W5 octagon, its fixed '
        'four-angle-cell catalog and canonical midpoint-centered translations. '
        'A failed scale means catalog/translation failure, not impossibility of '
        'placement. The analytic W3 chord-rounding bridge is not Lean-checked; '
        'the Python W5 checker is not a Lean kernel. No competitive bound or '
        'Moser optimum is claimed.')
DENOM = 1024


def read_source(source):
    if type(source) is not dict or set(source) != {'id', 'base_w5_source', 'scale_denominator',
                'lower_numerator', 'upper_numerator', 'max_bisections'}:
        raise ValueError('W6 source exact fields required')
    if type(source['id']) is not str or not w0._NAME.fullmatch(source['id']):
        raise ValueError('invalid case id')
    raw = source['base_w5_source']
    if w0.digest(raw) != BASE_SOURCE_SHA:
        raise ValueError('W6 pinned W5 parent source changed')
    poly,n,q,budget,policy,cells = w5.read_source(raw)
    if (policy != 'SE2_ONLY' or any(hand != 1 for _,_,hand in cells) or
            (n,q) != (2,F(1,4)) or budget < len(w3.grid_dictionary(n,q))):
        raise ValueError('W6 needs complete pinned SE2 W5 source')
    if type(source['scale_denominator']) is not int or source['scale_denominator'] != DENOM:
        raise ValueError('unsupported dyadic denominator')
    lo=source['lower_numerator'];hi=source['upper_numerator'];steps=source['max_bisections']
    if any(type(x) is not int for x in (lo,hi,steps)) or not (0<lo<hi==DENOM) or not (2<=steps<=10):
        raise ValueError('invalid bracket or budget')
    if min(v[0] for v in poly)+max(v[0] for v in poly) != 0 or min(v[1] for v in poly)+max(v[1] for v in poly) != 0:
        raise ValueError('homothety requires base bounding box centered at origin')
    if any(w0.cross(poly[j],poly[(j+1)%len(poly)],(F(0),F(0)))<=0 for j in range(len(poly))):
        raise ValueError('homothety requires origin strictly inside convex polygon')
    return poly,n,q,budget,policy,cells,lo,hi,steps


def scale_polygon(polygon,numerator):
    if type(numerator) is not int or numerator<=0 or numerator>DENOM:
        raise ValueError('invalid scale numerator')
    f=F(numerator,DENOM)
    return tuple((f*x,f*y) for x,y in polygon)


def scaled_source(raw,polygon):
    return {**raw,'container_polygon':[[str(a),str(b)]for a,b in polygon]}


def assess(polygon,cells,paths,epsilon,numerator):
    """Test the *fixed* finite catalog; a gap is not an impossibility theorem."""
    poly=scale_polygon(polygon,numerator)
    for index,path in enumerate(paths):
        if w5.choose(path,cells,poly,epsilon) is None:
            return {'numerator':numerator,'area_exact':str(w0.polygon_area(poly)),
                    'catalog_complete':False,'first_catalog_gap_path':index,
                    'checked_paths':index+1}
    return {'numerator':numerator,'area_exact':str(w0.polygon_area(poly)),
            'catalog_complete':True,'first_catalog_gap_path':None,
            'checked_paths':len(paths)}


def search(source):
    poly,n,q,budget,policy,cells,lo,hi,steps=read_source(source)
    paths=w3.grid_dictionary(n,q)
    epsilon=F(1,2*n)+q
    lower=assess(poly,cells,paths,epsilon,lo)
    upper=assess(poly,cells,paths,epsilon,hi)
    if lower['catalog_complete'] or not upper['catalog_complete']:
        raise ValueError('pinned W6 bracket endpoints failed: require catalog gap below and full catalog above')
    orig_low,orig_hi=lo,hi
    trials=[]
    for _ in range(steps):
        if hi-lo<=1:break
        mid=(lo+hi)//2
        res=assess(poly,cells,paths,epsilon,mid)
        trials.append(res)
        if res['catalog_complete']:hi=mid
        else:lo=mid
    return {'baseline_lower':lower,'baseline_upper':upper,'trials':trials,
            'final_lower':lo,'final_upper':hi,'grid_converged':hi-lo==1,
            'baseline_area_exact':str(w0.polygon_area(poly)),
            'best_area_exact':str(w0.polygon_area(scale_polygon(poly,hi))),
            'source_polygon':poly}
