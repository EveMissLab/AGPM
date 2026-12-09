"""Exact rational finite-union/multiplicity certificate; standalone Python stdlib."""
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path

# Rectangles (left, bottom, right, top), all rational.
RECTS = [
    (Q(0), Q(0), Q(1), Q(1, 2)),
    (Q(1, 2), Q(0), Q(3, 2), Q(1, 2)),
    (Q(1, 2), Q(1, 4), Q(5, 4), Q(3, 4)),
]

def area(rect):
    x0,y0,x1,y1=rect
    assert x0 < x1 and y0 < y1
    return (x1-x0)*(y1-y0)

def intersect(a, b):
    x0=max(a[0],b[0]); x1=min(a[2],b[2]); y0=max(a[1],b[1]); y1=min(a[3],b[3])
    if x1 <= x0 or y1 <= y0: return Q(0)
    return (x1-x0)*(y1-y0)

def exact_multiplicity(rects):
    xs=sorted(set([x for a in rects for x in (a[0],a[2])]))
    ys=sorted(set([y for a in rects for y in (a[1],a[3])]))
    union=Q(0); mass=Q(0); second=Q(0); excess=Q(0)
    multiplicities={}
    for x0,x1 in zip(xs,xs[1:]):
      for y0,y1 in zip(ys,ys[1:]):
        xm=(x0+x1)/2; ym=(y0+y1)/2
        m=sum((a[0] <= xm <= a[2] and a[1] <= ym <= a[3]) for a in rects)
        dA=(x1-x0)*(y1-y0)
        if m:
            union+=dA
            mass+=m*dA
            second+=m*m*dA
            excess+=(m-1)*dA
            multiplicities[m]=multiplicities.get(m,Q(0))+dA
    return dict(union=union,mass=mass,second=second,excess=excess,
                histogram=multiplicities)

def rational_str(q):
    return f'{q.numerator}/{q.denominator}'

def output_certificate(path):
    a=exact_multiplicity(RECTS)
    pair_sum=sum((intersect(x,y) for x,y in combinations(RECTS,2)),Q(0))
    assert a['mass']==sum(map(area,RECTS),Q(0))
    assert a['mass']-a['excess']==a['union']
    assert a['second']==a['mass']+2*pair_sum
    assert a['union']*a['second']>=a['mass']*a['mass']
    cert={
        'model':'finite rational rectangles; not a Moser proof',
        'rectangles':[[rational_str(x) for x in rect] for rect in RECTS],
        'union_area':rational_str(a['union']),
        'sum_areas':rational_str(a['mass']),
        'double_counted_excess':rational_str(a['excess']),
        'second_moment':rational_str(a['second']),
        'sum_pair_intersections':rational_str(pair_sum),
        'cs_lower_bound':rational_str(a['mass']*a['mass']/a['second']),
        'multiplicity_histogram':{str(m):rational_str(v) for m,v in a['histogram'].items()},
        'checks':{'mass_minus_excess_equals_union':True,
                  'square_integral_pairwise_identity':True,
                  'cauchy_schwarz':True}}
    Path(path).write_text(json.dumps(cert,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    return cert

if __name__=='__main__':
    import sys
    print(json.dumps(output_certificate(sys.argv[1] if len(sys.argv)>1 else 'overlap_certificate.json'),indent=2))
