"""Independent W1 parameter-cell checker, no imports from W1 source/producer or W0 core.

Uses upstream AGPM-M1's independent rule checker for polygon membership.
Mathematical bridge: affine interpolation + convexity of the polygon.
The bridge is audited in Python here; it is not a Lean/Coq kernel proof.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .m1_formula import Affine, AllOf, encode, exact
from .m1_checker import verify_certificate
import hashlib
import json
import re

SCHEMA='agpm-moser-w1-affine-family-v1'
SCOPE='ALL_REAL_PARAMETERS_IN_LISTED_AFFINE_UNIT_POLYLINE_FAMILIES_ONLY'
BRIDGE='CONVEX_ENDPOINT_INTERPOLATION_WITH_CELLWISE_AFFINE_ISOMETRIC_PLACEMENTS'
CLAIM='AFFINE_FAMILY_PARAMETER_PLACEMENTS_CERTIFIED'

@dataclass(frozen=True)
class CheckResult:
    accepted:bool
    verdict:str
    detail:str


def require(ok,msg):
    if not ok:raise ValueError(msg)


def fields(o,expected):
    require(type(o) is dict and set(o)==set(expected),'unexpected/missing fields')


def num(v):
    require(type(v) is str and 0<len(v)<=100,'bad rational type/length')
    q=exact(v)
    require(q.numerator.bit_length()<=512 and q.denominator.bit_length()<=512,'rational budget exceeded')
    return q


def point(p):
    require(type(p) is list and len(p)==2,'bad point')
    return num(p[0]),num(p[1])


def affine(v):
    require(type(v) is list and len(v)==2,'bad affine coefficients')
    return num(v[0]),num(v[1])


def affine_xy(v):
    require(type(v) is list and len(v)==2,'bad affine 2D point')
    return affine(v[0]),affine(v[1])


def evaluate(f,t):return f[0]+f[1]*t


def interval(v):
    a,b=point(v)
    require(a<b,'bad closed interval')
    return a,b


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def convex_polygon(v):
    require(type(v) is list and 3<=len(v)<=16,'bad polygon length')
    p=tuple(point(x) for x in v)
    require(len(set(p))==len(p),'duplicate polygon vertex')
    n=len(p)
    twice=sum((p[j][0]*p[(j+1)%n][1]-p[j][1]*p[(j+1)%n][0] for j in range(n)),F(0))
    require(twice>0,'nonpositive polygon area')
    for i in range(n):
        a,b,c=p[i],p[(i+1)%n],p[(i+2)%n]
        require(cross(a,b,c)>0,'polygon not strictly convex')
        require(all(cross(a,b,x)>=0 for x in p),'polygon contains reflex angle')
    return p,twice/2


def polygon_formula(v):
    atoms=[]
    for i in range(len(v)):
        x,y=v[i];x1,y1=v[(i+1)%len(v)]
        dx,dy=x1-x,y1-y
        atoms.append(Affine((dy,-dx),dx*y-dy*x,'le'))
    f=atoms[0]
    for a in atoms[1:]:f=AllOf(f,a)
    return encode(f)


def family(raw):
    fields(raw,{'id','parameter_interval','base_point_affine','links','placement_cells'})
    name=raw['id']
    require(type(name) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',name) is not None,'family id')
    a,b=interval(raw['parameter_interval'])
    base=affine_xy(raw['base_point_affine'])
    links=raw['links']
    require(type(links) is list and 1<=len(links)<=32,'link count')
    parsed=[]
    total_const=F(0);total_slope=F(0)
    for link in links:
        fields(link,{'unit_direction','length_affine'})
        dx,dy=point(link['unit_direction'])
        require(dx*dx+dy*dy==1,'non-unit direction')
        l=affine(link['length_affine'])
        require(evaluate(l,a)>0 and evaluate(l,b)>0,'nonpositive link length at endpoint')
        total_const+=l[0];total_slope+=l[1]
        parsed.append(((dx,dy),l))
    require(total_const==1 and total_slope==0,'total length not identically one')
    cells=raw['placement_cells']
    require(type(cells) is list and 1<=len(cells)<=16,'cell count')
    start=a;parsed_cells=[]
    for c in cells:
        fields(c,{'interval','motion'})
        x,y=interval(c['interval'])
        require(x==start and y<=b,'parameter cells not exhaustive/non-overlapping')
        start=y
        motion=c['motion']; fields(motion,{'cos','sin','handedness','translation_affine'})
        c0=num(motion['cos']);s0=num(motion['sin']);hand=motion['handedness']
        require(type(hand) is int and hand in (-1,1),'handedness')
        require(c0*c0+s0*s0==1,'non-isometric motion')
        translation=affine_xy(motion['translation_affine'])
        parsed_cells.append(((x,y),(c0,s0,hand,translation)))
    require(start==b,'parameter cells fail to cover right endpoint')
    return name,base,tuple(parsed),tuple(parsed_cells)


def vertices(base,links,motion,t):
    x=evaluate(base[0],t);y=evaluate(base[1],t)
    p=[(x,y)]
    for (dx,dy),length in links:
        v=evaluate(length,t)
        x=x+v*dx;y=y+v*dy
        p.append((x,y))
    c,s,e,tr=motion
    tx=evaluate(tr[0],t);ty=evaluate(tr[1],t)
    return tuple((c*x-e*s*y+tx,s*x+e*c*y+ty) for x,y in p)


def verify(cert):
    try:
        fields(cert,{'schema','scope','bridge','source','source_sha256','polygon_area_exact',
                     'family_count','cell_count','endpoint_witness_count','families','claim',
                     'forall_parameters_in_declared_families','exists_isometry_per_parameter',
                     'covers_all_unit_length_curves','global_moser_proved','external_bound_improved',
                     'lean_machine_checked'})
        require(cert['schema']==SCHEMA and cert['scope']==SCOPE,'invalid schema/scope')
        require(cert['bridge']==BRIDGE and cert['claim']==CLAIM,'unlicensed theorem bridge or claim')
        require(cert['forall_parameters_in_declared_families'] is True and
                cert['exists_isometry_per_parameter'] is True,'missing quantified scope')
        require(cert['covers_all_unit_length_curves'] is False and
                cert['global_moser_proved'] is False and
                cert['external_bound_improved'] is False and
                cert['lean_machine_checked'] is False,'forbidden global/formal claim')
        src=cert['source']
        fields(src,{'polygon','families'})
        payload=(json.dumps(src,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
        require(cert['source_sha256']==hashlib.sha256(payload).hexdigest(),'source SHA mismatch')
        poly,area=convex_polygon(src['polygon'])
        require(cert['polygon_area_exact']==str(area),'polygon area mismatch')
        data=src['families'];out=cert['families']
        require(type(data) is list and 1<=len(data)<=16,'source family count')
        require(type(out) is list and len(data)==len(out),'receipt family count')
        require(type(cert['family_count']) is int and cert['family_count']==len(data),'family count mismatch')
        formula=polygon_formula(poly)
        seen=set();nc=0;nw=0
        for original,reported in zip(data,out):
            name,base,links,cells=family(original)
            require(name not in seen,'duplicate family name')
            seen.add(name)
            fields(reported,{'id','cells'})
            require(reported['id']==name,'family id/order mismatch')
            cell_out=reported['cells']
            require(type(cell_out) is list and len(cell_out)==len(cells),'cell receipts count')
            for ((a,b),motion),co in zip(cells,cell_out):
                fields(co,{'interval','endpoints'})
                require(co['interval']==[str(a),str(b)],'cell interval mismatch')
                end=co['endpoints']
                require(type(end) is list and len(end)==2,'must verify both closed cell endpoints')
                for t,rr in zip((a,b),end):
                    fields(rr,{'parameter','transformed_vertices','m1_vertex_receipts'})
                    require(rr['parameter']==str(t),'endpoint parameter mismatch')
                    expected=vertices(base,links,motion,t)
                    require(rr['transformed_vertices']==[[str(x),str(y)] for x,y in expected],
                            'transformed vertex mismatch')
                    m1=rr['m1_vertex_receipts']
                    require(type(m1) is list and len(m1)==len(expected),'M1 witness count')
                    for (x,y),proof in zip(expected,m1):
                        require(type(proof) is dict,'M1 witness must be a map')
                        require(proof.get('formula')==formula,'M1 polygon predicate mismatch')
                        require(proof.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                                    [str(y-F(1,4)),str(y+F(1,4))]],
                                'M1 host box mismatch')
                        require(proof.get('claim')=='WITNESS_PROVED' and proof.get('witness')==[str(x),str(y)],
                                'M1 witness mismatch')
                        q=verify_certificate(proof)
                        require(q.accepted and q.verdict=='ACCEPTED_WITNESS_PROVED',
                                'upstream AGPM M1 rule checker rejected a vertex')
                        nw+=1
                nc+=1
        require(type(cert['cell_count']) is int and cert['cell_count']==nc,'total cell count mismatch')
        require(type(cert['endpoint_witness_count']) is int and cert['endpoint_witness_count']==nw,
                'endpoint witness count mismatch')
        return CheckResult(True,'ACCEPTED_CONTINUUM_AFFINE_FAMILIES',
                           f'{len(data)} families, {nc} closed parameter cells, {nw} exact M1 endpoint witnesses; '
                           'ALL real parameter values in declared families only; NO universal Moser claim')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError) as e:
        return CheckResult(False,'REJECTED',str(e)[:230])
