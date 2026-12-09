"""W7 producer-side exact 8-facet support-offset descent for W6's pinned octagon.

Every chosen W6 W5 pose is transported by the geometric bounding-centre
shift. Eight *independent* inward support offsets are permitted. The resulting
sufficient facet-slack inequalities are valid for all real Cayley t in each
selected interval, but optimization is only within a bounded grid/search rule.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0, moser_w3_core as w3, moser_w5_core as w5

SCHEMA='agpm-moser-w7-eight-facet-exact-descent-v1'
SCOPE='PINNED_W6_W5_SE2_EIGHT_INDEPENDENT_FACET_OFFSETS_FIXED_NORMS'
BRIDGE='W5_INTERVAL_MARGIN_PLUS_CENTER_SHIFT_EXACT_FACET_SLACK'
PARENT_SOURCE_SHA='9915954fe6d5c742de6a0b5e4568dac5162e1383bc5336c1300aa1e0ff93e9b5'
PARENT_CERT_SHA='1295e338cd9036d5e8e911768e01dae52e90fa1fdb9225f6f5fb4050a42de521'
NORMALS=((F(0),F(-1)),(F(1),F(-1)),(F(1),F(0)),(F(1),F(1)),
         (F(0),F(1)),(F(-1),F(1)),(F(-1),F(0)),(F(-1),F(-1)))
NOTE=('Eight support offsets, fixed rational facet normals, and a bounded 1/8192 '
      'greedy one-step neighborhood only. Original W5 placements stay valid '
      'under a proved bounding-center shift. Catalog coverage inherits the '
      'W3 arclength mesh bridge and independently checked W5 finite-net '
      'certificates; neither Lean formalization nor Moser optimality is claimed. '
      'A failed neighbor means only this pinned certificate/search rule fails.')


def parse_source(src):
    if type(src) is not dict or set(src)!={'id','parent_source_sha256','parent_certificate_sha256',
                                         'offset_denominator','max_moves','max_offset_steps','search_policy'}:
        raise ValueError('W7 exact source schema differs')
    if type(src['id']) is not str or not w0._NAME.fullmatch(src['id']):
        raise ValueError('bad W7 source id')
    if (src['parent_source_sha256'],src['parent_certificate_sha256'])!=(PARENT_SOURCE_SHA,PARENT_CERT_SHA):
        raise ValueError('W7 parent W5 must be the pinned W6 winning certificate')
    if type(src['offset_denominator']) is not int or src['offset_denominator']!=8192:
        raise ValueError('W7 exact offset grid is 1/8192')
    if type(src['max_moves']) is not int or not 1<=src['max_moves']<=512:
        raise ValueError('W7 move budget outside range')
    if type(src['max_offset_steps']) is not int or not 1<=src['max_offset_steps']<=96:
        raise ValueError('W7 individual offset budget outside range')
    if src['search_policy']!='GREEDY_EXACT_AREA_EIGHT_FACET_FIXED_W5_POSES':
        raise ValueError('W7 search policy changed')
    return src['max_moves'],src['max_offset_steps'],src['offset_denominator']


def dot(n,p):return n[0]*p[0]+n[1]*p[1]


def supports(poly):
    if len(poly)!=8:raise ValueError('W7 requires eight ordered facet edges')
    values=[]
    for i,n in enumerate(NORMALS):
        b=dot(n,poly[i])
        if dot(n,poly[(i+1)%8])!=b or any(dot(n,p)>b for p in poly):
            raise ValueError('W7 normal/vertex ordering differs from pinned octagon')
        values.append(b)
    return tuple(values)


def intersection(n,a,m,b):
    det=n[0]*m[1]-n[1]*m[0]
    if det==0:raise ValueError('parallel support lines')
    return ((a*m[1]-n[1]*b)/det, (n[0]*b-a*m[0])/det)


def polygon_from_offsets(base_support,count,denom):
    if len(count)!=8 or any(type(k) is not int or k<0 for k in count):
        raise ValueError('eight nonnegative integer offset steps needed')
    h=tuple(b-F(k,denom) for b,k in zip(base_support,count))
    pts=tuple(intersection(NORMALS[(j-1)%8],h[(j-1)%8],NORMALS[j],h[j]) for j in range(8))
    # Strong check: all eight facet normals remain active, strict convexity.
    for j,n in enumerate(NORMALS):
        if (dot(n,pts[j])!=h[j] or dot(n,pts[(j+1)%8])!=h[j] or
            any(dot(n,p)>h[j] for p in pts)):
            raise ValueError('facet became inactive or geometry invalid')
    validated=w0.polygon([[str(x),str(y)] for x,y in pts])
    if validated!=pts:raise ValueError('polygon canonicalization changed')
    return pts


def center_shift(count,denom):
    # Right support is index 2, left index 6; bottom 0, top 4.
    return (F(count[6]-count[2],2*denom), F(count[0]-count[4],2*denom))


def slack_ledger(parent):
    raw=parent['source']
    poly,n,q,budget,policy,cells=w5.read_source(raw)
    if w0.digest(raw)!=PARENT_SOURCE_SHA or w0.digest(parent)!=PARENT_CERT_SHA:
        raise ValueError('parent receipt not pinned')
    if policy!='SE2_ONLY' or any(c[2]!=1 for c in cells):
        raise ValueError('parent orientation changed')
    paths=w3.grid_dictionary(n,q)
    if n!=2 or q!=F(1,4) or budget<len(paths) or len(parent['placements'])!=len(paths):
        raise ValueError('W7 requires exhaustive W6 baseline dictionary')
    base=supports(poly)
    eps=F(1,2*n)+q
    ledger=[None]*8
    for index,row in enumerate(parent['placements']):
        if row['path_index']!=index:raise ValueError('parent path order invalid')
        cell=cells[row['angle_cell_index']]
        t,h,hand=cell
        ci,si=w5.trig_interval(t,h)
        tx,ty=(w0.rational(z) for z in row['translation'])
        for p in paths[index]:
            xi,yi=w5.rotate_point_interval(p,ci,si,hand)
            xi=w5.add(xi,(tx,tx));yi=w5.add(yi,(ty,ty))
            for j,nrm in enumerate(NORMALS):
                bound=w5.add(w5.scale(xi,nrm[0]),w5.scale(yi,nrm[1]))[1]
                rem=base[j]-bound-eps*(abs(nrm[0])+abs(nrm[1]))
                if ledger[j] is None or rem<ledger[j]:ledger[j]=rem
    if any(v is None or v<0 for v in ledger):
        raise ValueError('W6 parent selected path has insufficient certified margin')
    return poly,base,tuple(ledger)


def feasible(count,denom,max_per,ledger,base_area,base_support):
    if len(count)!=8 or any(type(v) is not int or not 0<=v<=max_per for v in count):
        return None
    shift=center_shift(count,denom)
    for j,n in enumerate(NORMALS):
        if F(count[j],denom)+dot(n,shift)>ledger[j]:return None
    try:poly=polygon_from_offsets(base_support,count,denom)
    except ValueError:return None
    area=w0.polygon_area(poly)
    if area<=0 or area>base_area:return None
    return area,poly,shift


def search(source,base,slack):
    max_moves,max_per,denom=parse_source(source)
    base_area=w0.polygon_area(polygon_from_offsets(base,(0,)*8,denom))
    steps=[0]*8; trace=[]; current=base_area
    for _ in range(max_moves):
        best=None
        for j in range(8):
            nxt=steps.copy();nxt[j]+=1
            candidate=feasible(nxt,denom,max_per,slack,base_area,base)
            if candidate is None or candidate[0]>=current:continue
            # Smaller exact area wins; facet index is deterministic tie-break.
            if best is None or (candidate[0],j)<(best[0],best[1]):
                best=(candidate[0],j,nxt)
        if best is None:break
        current,j,steps=best
        trace.append({'move_number':len(trace)+1,'facet_index':j,
                      'offset_steps':steps.copy(),'area_exact':str(current)})
    final=feasible(steps,denom,max_per,slack,base_area,base)
    if final is None or final[0]!=current:raise RuntimeError('W7 exact optimizer inconsistent')
    another=any(feasible(steps[:j]+[steps[j]+1]+steps[j+1:],denom,max_per,slack,base_area,base)
                is not None for j in range(8))
    terminal=('BUDGET_EXHAUSTED' if len(trace)==max_moves and another else
              'NO_FEASIBLE_IMPROVING_UNIT_STEP')
    return trace,tuple(steps),final,terminal,base_area
