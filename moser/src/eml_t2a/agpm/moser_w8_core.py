"""W8 exact rational facet-direction perturbations.

Producer-side helper: untrusted until independent W8 checker accepts receipts.
Uses W7/W6 verified support slack and a conservative W6 bounding box to
transport an entire fixed Cayley interval family under small normal tilts.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0, moser_w7_core as w7

SCHEMA='agpm-moser-w8-rational-normal-tilt-v1'
SCOPE='W7_PINNED_EIGHT_FACET_RATIONAL_NORMAL_TILTS_FIXED_W6_INTERVAL_POSES'
BRIDGE='W6_FACET_SLACK_W7_PINNED_PARENT_PLUS_EXACT_BBOX_PERTURBATION'
PARENT_REFERENCE_SHA='c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3'
PARENT_MAIN_SHA='4ec9921a46786c9b6d0f31c083334a79db5a879ce836fefc59638b5a14fafbb8'
NORMALS=w7.NORMALS
NOTE=('Exact rational direction tilts of eight active supporting lines; '
      'bounded greedy signed-grid search with fixed support RHS and the '
      'W6-selected complete SE2 Cayley intervals transported by bounding-center '
      'translation. Slack uses a conservative W6 coordinate box; W5 performs '
      'a second complete finite-dictionary check. This is not a continuous '
      'local optimum, a competitive Moser bound, or a Lean proof.')

def parse_source(s):
    keys={'id','parent_w7_replay_sha256','parent_w7_main_certificate_sha256',
          'tilt_denominator','max_moves','max_abs_tilt_steps','search_policy'}
    if type(s) is not dict or set(s)!=keys:raise ValueError('W8 source schema changed')
    if type(s['id']) is not str or not w0._NAME.fullmatch(s['id']):raise ValueError('invalid source id')
    if (s['parent_w7_replay_sha256'],s['parent_w7_main_certificate_sha256'])!=(PARENT_REFERENCE_SHA,PARENT_MAIN_SHA):
        raise ValueError('W8 requires pinned W7 parent evidence')
    if type(s['tilt_denominator']) is not int or s['tilt_denominator']!=32768:
        raise ValueError('normal tilt grid 1/32768 is fixed')
    if type(s['max_moves']) is not int or not 1<=s['max_moves']<=128:
        raise ValueError('move budget unsupported')
    if type(s['max_abs_tilt_steps']) is not int or not 1<=s['max_abs_tilt_steps']<=48:
        raise ValueError('tilt budget unsupported')
    if s['search_policy']!='GREEDY_EXACT_AREA_SIGNED_NORMAL_TILTS_FIXED_RHS':
        raise ValueError('search policy changed')
    return s['tilt_denominator'],s['max_moves'],s['max_abs_tilt_steps']


def normals_of(counts,denom):
    if len(counts)!=8 or any(type(k) is not int for k in counts):
        raise ValueError('eight signed normal tilt counts required')
    ans=[]
    for (x,y),k in zip(NORMALS,counts):
        a=F(k,denom)
        ans.append((x-a*y,y+a*x))
    return tuple(ans)


def polygon_from_tilts(h,counts,denom):
    """Intersection of all eight tilted support halfplanes, exact rational."""
    if len(h)!=8 or any(type(v) is not F for v in h):raise ValueError('eight exact supports')
    norms=normals_of(counts,denom)
    pts=tuple(w7.intersection(norms[(i-1)%8],h[(i-1)%8],norms[i],h[i]) for i in range(8))
    w0.polygon([[str(x),str(y)] for x,y in pts])
    for i,n in enumerate(norms):
        if (w7.dot(n,pts[i])!=h[i] or w7.dot(n,pts[(i+1)%8])!=h[i]
                or any(w7.dot(n,p)>h[i] for p in pts)):
            raise ValueError('inactive, inverted or redundant facet')
    return pts


def bounding_center(poly):
    return ((min(x for x,y in poly)+max(x for x,y in poly))/2,
            (min(y for x,y in poly)+max(y for x,y in poly))/2)


def parent_inputs(main):
    """Caller must separately check parent W7 certificate before using this."""
    base=tuple(w0.rational(z) for z in main['baseline_support_exact'])
    slack=tuple(w0.rational(z) for z in main['certified_base_facet_slack_exact'])
    offset=tuple(main['chosen_offset_steps'])
    h=tuple(b-F(k,8192) for b,k in zip(base,offset))
    old=tuple(tuple(w0.rational(z) for z in xy) for xy in main['new_container_polygon'])
    if polygon_from_tilts(h,(0,)*8,32768)!=old:raise ValueError('parent W7 geometry mismatch')
    w6=main['parent_w5_certificate']['source']['container_polygon']
    bounding=tuple(tuple(w0.rational(z) for z in p) for p in w6)
    mx=max(abs(x) for x,y in bounding); my=max(abs(y) for x,y in bounding)
    return base,slack,h,old,(mx,my)


def trial(counts,denom,max_abs,base,slack,h,bounds,base_area):
    if len(counts)!=8 or any(type(k) is not int or abs(k)>max_abs for k in counts):return None
    try:poly=polygon_from_tilts(h,counts,denom)
    except (ValueError,ZeroDivisionError):return None
    area=w0.polygon_area(poly)
    if not F(0)<area<=base_area:return None
    centre=bounding_center(poly)
    normals=normals_of(counts,denom)
    mx,my=bounds
    eps=F(1,2)
    residual=[]
    for i,(n,n0) in enumerate(zip(normals,NORMALS)):
        delta=(n[0]-n0[0],n[1]-n0[1])
        bound=(base[i]-slack[i]-eps*(abs(n0[0])+abs(n0[1]))
               +abs(delta[0])*mx+abs(delta[1])*my
               +w7.dot(n,centre)+eps*(abs(n[0])+abs(n[1])))
        rem=h[i]-bound
        if rem<0:return None
        residual.append(rem)
    return area,poly,centre,tuple(residual)


def search(source,main):
    den,max_moves,max_abs=parse_source(source)
    base,slack,h,old,bounds=parent_inputs(main)
    baseline=w0.polygon_area(old)
    counts=[0]*8;trace=[];current=baseline
    for _ in range(max_moves):
        best=None
        for i in range(8):
            for direction in (-1,1):
                next_steps=counts.copy();next_steps[i]+=direction
                result=trial(next_steps,den,max_abs,base,slack,h,bounds,baseline)
                if result is None or result[0]>=current:continue
                choice=(result[0],i,direction,next_steps)
                if best is None or choice[:3]<best[:3]:best=choice
        if best is None:break
        current,j,direction,counts=best
        trace.append({'move_number':len(trace)+1,'facet_index':j,
                      'direction':direction,'signed_tilt_steps':counts.copy(),
                      'area_exact':str(current)})
    final=trial(counts,den,max_abs,base,slack,h,bounds,baseline)
    if final is None or final[0]!=current:raise RuntimeError('W8 endpoint inconsistent')
    has_next=False
    for i in range(8):
        for sign in (-1,1):
            probe=counts.copy();probe[i]+=sign
            v=trial(probe,den,max_abs,base,slack,h,bounds,baseline)
            if v is not None and v[0]<current:has_next=True
    terminal=('BUDGET_EXHAUSTED' if len(trace)==max_moves and has_next
              else 'NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR')
    return {'base_support':base,'slack':slack,'fixed_rhs':h,'w6_bbox_abs':bounds,
            'initial_polygon':old,'initial_area':baseline,'trace':trace,
            'counts':tuple(counts),'final':final,'terminal':terminal}
