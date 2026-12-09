"""W10 producer-side exact Cayley subcell reallocation and uniform support erosion.

Finite research domain: W9 pinned 8-facet polygon, W3 n=2 q=1/4,
four inherited SE(2) angle cells subdivided into eight closed subcells each.
Producer output is untrusted until the independent W10 checker accepts it.
"""
from __future__ import annotations
from fractions import Fraction as F
import json,hashlib

SCHEMA = 'agpm-moser-w10-cayley-subcell-reassignment-v1'
SCOPE = 'PINNED_W9_SE2_FINITE_NET_32_CAYLEY_SUBCELLS_UNIFORM_SUPPORT_EROSION'
BRIDGE = 'EXACT_RATIONAL_CAYLEY_INTERVAL_HALFPLANES_WITH_PATHWISE_TRANSLATIONS'
PARENT_SHA = '2d85398cb90ecde912188fa1c7eaa079c1d74fd42a7f8a1601974f52e9db488f'
OLD_AREA = F('830330978200443183710333/211541331529692799303680')
SUPPORTS = tuple(F(v,65536) for v in (57169,128417,73433,128817,57617,128905,73521,128457))
BASE_NORMALS=((F(0),-F(1)),(F(1),-F(1)),(F(1),F(0)),(F(1),F(1)),
              (F(0),F(1)),(-F(1),F(1)),(-F(1),F(0)),(-F(1),-F(1)))
STEPS=(0,12,0,0,0,0,0,-1)
NORMALS=tuple((x-F(k,32768)*y,y+F(k,32768)*x) for (x,y),k in zip(BASE_NORMALS,STEPS))
ANGLE_CENTERS=(F(0),F(1),F(-3,4),F(3,4))
ANGLE_RADIUS=F(1,2048)
PARTS=8
DENOM=65536
EPS=F(1,2)
NOTE=('All 1089 W3 n=2 q=1/4 finite paths only; 32 rational Cayley subcells '
      'refine four preexisting SE2 cells; every path receives one fixed rational '
      'translation valid for all real angles in its selected subcell and L-infinity '
      'perturbations of radius 1/2. The first unplaceable path at the next '
      'uniform-support grid step is a fixed-catalog failure, not geometric '
      'impossibility. W3 analytic approximation bridge and Python arithmetic '
      'checker remain outside Lean. No Moser optimality or new competitive bound.')


def digest(obj):
    return hashlib.sha256((json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')).hexdigest()


def dot(a,b): return a[0]*b[0]+a[1]*b[1]


def intersect(n,h,m,k):
    d=n[0]*m[1]-n[1]*m[0]
    if d==0:raise ValueError('parallel neighboring supporting lines')
    return ((h*m[1]-n[1]*k)/d,(n[0]*k-h*m[0])/d)


def polygon(steps):
    rhs=tuple(x-F(steps,DENOM) for x in SUPPORTS)
    pts=tuple(intersect(NORMALS[(i-1)%8],rhs[(i-1)%8],NORMALS[i],rhs[i]) for i in range(8))
    for j,n in enumerate(NORMALS):
        if (dot(n,pts[j])!=rhs[j] or dot(n,pts[(j+1)%8])!=rhs[j] or
            any(dot(n,p)>rhs[j] for p in pts)):
            raise ValueError('a support facet ceased to be active')
    cross=lambda a,b,c:(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
    if any(cross(pts[(j-1)%8],pts[j],pts[(j+1)%8])<=0 for j in range(8)):
        raise ValueError('polygon is not strictly convex CCW')
    area=sum((pts[i][0]*pts[(i+1)%8][1]-pts[(i+1)%8][0]*pts[i][1] for i in range(8)),F(0))/2
    if not F(0)<area<OLD_AREA and steps>0:raise ValueError('no strict area improvement')
    return pts,area


def subcells(parts=PARTS):
    if type(parts) is not int or parts!=PARTS:raise ValueError('only pinned eight-way division')
    return tuple((centre-ANGLE_RADIUS+F(2*j+1,parts)*ANGLE_RADIUS,
                  ANGLE_RADIUS/parts,1)
                 for centre in ANGLE_CENTERS for j in range(parts))


def dictionary():
    q=F(1,4);paths=[((F(0),F(0)),)]
    for i in (1,2):
        limit=F(i,2)+q/2;kmax=int(limit//q)
        allowed=((q*x,q*y) for x in range(-kmax,kmax+1) for y in range(-kmax,kmax+1))
        allowed=tuple(allowed)
        nxt=[]
        for p in paths:
            for z in allowed:
                if max(abs(z[0]-p[-1][0]),abs(z[1]-p[-1][1]))<=F(1,2)+q:
                    nxt.append(p+(z,))
        paths=nxt
    if len(paths)!=1089:raise AssertionError('W3 finite dictionary count changed')
    return tuple(paths)


def _interval(A,B):return A[0]+B[0],A[1]+B[1]

def _scale(I,k):
    a,b=I[0]*k,I[1]*k
    return (min(a,b),max(a,b))


def trig_bounds(cell):
    t,r,hand=cell
    if hand!=1 or r<=0:raise ValueError('only SE2 positive subcell radius')
    a,b=t-r,t+r
    square_min=F(0) if a<=0<=b else min(a*a,b*b)
    square_max=max(a*a,b*b)
    lo,hi=1+square_min,1+square_max
    def quotient(v,w):
        opts=(v/lo,v/hi,w/lo,w/hi)
        return min(opts),max(opts)
    return quotient(1-square_max,1-square_min),quotient(2*a,2*b)


def projection_table(paths,cells):
    vertices=tuple(sorted({point for path in paths for point in path}))
    vertex_ids={v:i for i,v in enumerate(vertices)}
    base=[]
    for cell in cells:
        ci,si=trig_bounds(cell)
        base.append(tuple(tuple(_interval(_scale(ci,nx*x+ny*y),
                                          _scale(si,ny*x-nx*y))[1]
                                for nx,ny in NORMALS)
                          for x,y in vertices))
    eps=tuple(EPS*(abs(x)+abs(y)) for x,y in NORMALS)
    return tuple(tuple(tuple(max(base[c][idx][j] for idx in ids)+eps[j]
                                for j in range(8))
                      for c in range(len(cells)))
                 for ids in (tuple(vertex_ids[v] for v in path) for path in paths))


def choose_translation(bounds,rhs):
    """Exact bounded halfplane feasibility; return canonical zero/axis/intersection witness."""
    limits=tuple(v-u for v,u in zip(rhs,bounds))
    # Fast zero and opposite-axis center checks; complete rational vertex fallback.
    if all(v>=0 for v in limits):return F(0),F(0)
    if NORMALS[0]==(F(0),-F(1)) and NORMALS[2]==(F(1),F(0)) and NORMALS[4]==(F(0),F(1)) and NORMALS[6]==(-F(1),F(0)):
        midpoint=((limits[2]-limits[6])/2,(limits[4]-limits[0])/2)
        if all(dot(n,midpoint)<=v for n,v in zip(NORMALS,limits)):return midpoint
    for i in range(8):
        for j in range(i+1,8):
            n,m=NORMALS[i],NORMALS[j]
            d=n[0]*m[1]-n[1]*m[0]
            if d==0:continue
            xy=((limits[i]*m[1]-n[1]*limits[j])/d,
                (n[0]*limits[j]-limits[i]*m[0])/d)
            if all(dot(nm,xy)<=v for nm,v in zip(NORMALS,limits)):
                return xy
    return None


def solve(steps,limit,probe_next=False):
    if type(steps) is not int or not 0<=steps<=512:raise ValueError('bad erosion steps')
    if type(limit) is not int or not 1<=limit<=1089:raise ValueError('bad path budget')
    poly,area=polygon(steps)
    paths=dictionary();cells=subcells()
    projections=projection_table(paths[:limit] if not probe_next else paths,cells)
    rhs=tuple(v-F(steps,DENOM) for v in SUPPORTS)
    records=[];counts=[0]*len(cells);minimum=None
    for i,angles in enumerate(projections[:limit]):
        result=None
        for j,proj in enumerate(angles):
            tr=choose_translation(proj,rhs)
            if tr is not None:
                sl=min(rhs[k]-proj[k]-dot(NORMALS[k],tr) for k in range(8))
                if sl<0:raise AssertionError('negative projected slack')
                result={'path_index':i,'angle_subcell_index':j,
                        'translation':[str(v) for v in tr],
                        'min_certified_slack_exact':str(sl)}
                counts[j]+=1
                minimum=sl if minimum is None else min(minimum,sl)
                break
        if result is None:raise ValueError(f'erosion {steps} was not feasible at path {i}')
        records.append(result)
    gap=None
    if probe_next:
        for i,angles in enumerate(projections):
            next_rhs=tuple(v-F(steps+1,DENOM) for v in SUPPORTS)
            if all(choose_translation(upper,next_rhs) is None for upper in angles):
                gap=i
                break
    return {'polygon':poly,'area':area,'placements':records,'counts':counts,
            'minimum_slack':minimum,'next_gap':gap}
