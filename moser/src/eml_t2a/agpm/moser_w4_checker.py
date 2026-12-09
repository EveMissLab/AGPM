"""Independent W4 verifier: no W4 producer, W4 core, or W3 producer import.

Re-enumerates grid through W3 independent checker, redoes every path's first
valid catalog placement, re-checks exact affine eroded-polygon M1 witnesses.
The continuum bridge's analytic lemma remains outside this Python kernel.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from . import moser_w1_checker as w1
from . import moser_w3_checker as w3c
from .m1_checker import verify_certificate

SCHEMA='agpm-moser-w4-motion-cover-v1'
SCOPE='FINITE_GRID_PATHWISE_EXISTENTIAL_RATIONAL_E2_SE2_CERTIFICATES'
BRIDGE='FINITE_NET_EXHAUSTION_CHORD_ROUNDING_WITH_PATHWISE_RIGID_TUBES'
SE2='SE2_ONLY';E2='E2_ALLOWED'
NOTE='E2/SE2 refers to actual receipt witnesses; finite-catalog failure is not geometric nonexistence. The noncompetitive all-curves implication uses the separately stated chord/rounding lemma.'

@dataclass(frozen=True)
class Verification:
    accepted: bool
    verdict: str
    detail: str


def need(cond,msg):
    if not cond:raise ValueError(msg)


def fields(o,expected):
    need(type(o) is dict and set(o)==set(expected),'invalid exact fields')


def parse_source(raw):
    fields(raw,{'id','container_polygon','mesh_intervals','grid_step','path_budget',
                'curve_class','tube_metric','orientation_policy','rotations'})
    need(type(raw['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',raw['id']) is not None,'bad case id')
    vertices,area=w1.convex_polygon(raw['container_polygon'])
    need(len(vertices)==4,'not a rectangle')
    a,b=vertices[0],vertices[2]
    need(vertices==(a,(b[0],a[1]),b,(a[0],b[1])),'noncanonical rectangle')
    n=raw['mesh_intervals'];budget=raw['path_budget']
    need(type(n) is int and 1<=n<=3 and type(budget) is int and 1<=budget<=20000,'invalid execution budget')
    q=w1.num(raw['grid_step'])
    need(q.numerator==1 and 2<=q.denominator<=8,'grid step mismatch')
    need(raw['curve_class']==w3c.CURVE_CLASS and raw['tube_metric']==w3c.TUBE_METRIC,'changed theorem definition')
    policy=raw['orientation_policy']
    need(policy in (SE2,E2),'unsupported orientation policy')
    v=raw['rotations'];need(type(v) is list and 1<=len(v)<=32,'catalog count')
    rotations=[]
    for r in v:
        fields(r,{'cos','sin','handedness'})
        c,s=w1.num(r['cos']),w1.num(r['sin']); e=r['handedness']
        need(type(e) is int and e in (-1,1),'handedness invalid')
        need(c*c+s*s==1,'not a rational isometry')
        need(policy!=SE2 or e==1,'reflection prohibited in SE2')
        need((c,s,e) not in rotations,'duplicate catalog orientation')
        rotations.append((c,s,e))
    return vertices,area,n,q,budget,policy,tuple(rotations)


def independent_placement(path,rotation,rect,epsilon):
    """Independent derivation of translation and box erosion inequalities."""
    c,s,h=rotation
    xs=[];ys=[]
    for x,y in path:
        xs.append(c*x-h*s*y);ys.append(s*x+h*c*y)
    left,bottom=rect[0]; right,top=rect[2]
    dx=(left+right-min(xs)-max(xs))/2
    dy=(bottom+top-min(ys)-max(ys))/2
    moved=tuple((x+dx,y+dy) for x,y in zip(xs,ys))
    if all(left+epsilon<=x and x<=right-epsilon and
           bottom+epsilon<=y and y<=top-epsilon for x,y in moved):
        return dx,dy,moved
    return None


def verify(receipt):
    try:
        fields(receipt,{'schema','scope','bridge','source','source_sha256','dictionary',
                        'container_area_exact','placements','unplaced_path_indices','vertex_witnesses',
                        'agpm_m1_witness_count','reflection_used','all_accepted_placements_in_SE2',
                        'outcome','covers_all_normalized_1_lipschitz_curves',
                        'se2_cover_certified_by_this_receipt','e2_cover_certified_by_this_receipt',
                        'optimal_moser_cover_proved','competitive_moser_bound_proved',
                        'finite_catalog_failure_is_counterexample','lean_machine_checked','note'})
        need(receipt['schema']==SCHEMA and receipt['scope']==SCOPE and receipt['bridge']==BRIDGE,'wrong W4 theorem bridge')
        poly,area,n,q,budget,policy,catalog=parse_source(receipt['source'])
        need(receipt['source_sha256']==w3c.sha(receipt['source']),'source changed')
        need(receipt['container_area_exact']==str(area),'area changed')
        paths=w3c.dictionary(n,q)
        count=len(paths); processed=min(budget,count)
        eps=F(1,2*n)+q
        record=receipt['dictionary']
        fields(record,{'total_paths','processed_paths','all_paths_sha256','prefix_sha256',
                       'epsilon','exhausted','rounded_paths_are_length_one_not_guaranteed'})
        need(type(record['total_paths']) is int and record['total_paths']==count and
             type(record['processed_paths']) is int and record['processed_paths']==processed,'dictionary counts inconsistent')
        need(record['all_paths_sha256']==w3c.sha(w3c.marshal(paths)) and
             record['prefix_sha256']==w3c.sha(w3c.marshal(paths[:processed])),'dictionary reconstruction mismatch')
        exhausted=processed==count
        need(record['epsilon']==str(eps) and record['exhausted'] is exhausted and
             record['rounded_paths_are_length_one_not_guaranteed'] is True,
             'invalid rounding radius or dictionary status')
        expected=[];missing=[];pt_set=set()
        for path_i,path in enumerate(paths[:processed]):
            found=False
            for r_i,r in enumerate(catalog):
                trans=independent_placement(path,r,poly,eps)
                if trans is not None:
                    x,y,verts=trans
                    expected.append((path_i,r_i,x,y,verts))
                    pt_set.update(verts)
                    found=True
                    break
            if not found:missing.append(path_i)
        pts=tuple(sorted(pt_set))
        need(type(receipt['placements']) is list and len(receipt['placements'])==len(expected),
             'path placements omitted, duplicated or added')
        need(type(receipt['unplaced_path_indices']) is list and
             all(type(k) is int for k in receipt['unplaced_path_indices']) and
             receipt['unplaced_path_indices']==missing,
             'missing path index changed')
        point_index={p:i for i,p in enumerate(pts)}
        for item,(i,j,x,y,verts) in zip(receipt['placements'],expected):
            fields(item,{'path_index','rotation_index','translation','vertex_indices'})
            need(type(item['path_index']) is int and item['path_index']==i and
                 type(item['rotation_index']) is int and item['rotation_index']==j and
                 item['translation']==[str(x),str(y)] and
                 type(item['vertex_indices']) is list and
                 all(type(k) is int for k in item['vertex_indices']) and
                 item['vertex_indices']==[point_index[p] for p in verts],
                 'path placement / isometry / witness mapping forged')
        accepted=receipt['vertex_witnesses']
        need(type(accepted) is list and len(accepted)==len(pts),'AGPM-M1 point list missing/duplicate')
        target_formula=w3c.expected_formula(poly,eps)
        for item,p in zip(accepted,pts):
            fields(item,{'point','m1_witness'})
            x,y=p
            need(item['point']==[str(x),str(y)],'M1 witness point changed')
            proof=item['m1_witness']
            need(type(proof) is dict and proof.get('claim')=='WITNESS_PROVED' and
                 proof.get('formula')==target_formula and
                 proof.get('witness')==[str(x),str(y)] and
                 proof.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                    [str(y-F(1,4)),str(y+F(1,4))]],'AGPM M1 source conditions do not match')
            check=verify_certificate(proof)
            need(check.accepted and check.verdict=='ACCEPTED_WITNESS_PROVED','AGPM M1 checker failed')
        need(type(receipt['agpm_m1_witness_count']) is int and
             receipt['agpm_m1_witness_count']==len(pts),'M1 evidence count changed')
        reflected=any(catalog[e[1]][2]==-1 for e in expected)
        complete=exhausted and len(missing)==0
        status=('NOT_EXHAUSTED' if not exhausted else
                'FINITE_CATALOG_INSUFFICIENT' if missing else
                'EXHAUSTIVE_MOTION_COVER_CERTIFIED')
        need(receipt['reflection_used'] is reflected and receipt['all_accepted_placements_in_SE2'] is not reflected,
             'orientation group labels changed')
        need(receipt['outcome']==status and receipt['covers_all_normalized_1_lipschitz_curves'] is complete and
             receipt['se2_cover_certified_by_this_receipt'] is (complete and not reflected) and
             receipt['e2_cover_certified_by_this_receipt'] is complete,
             'logical promotion from finite catalog/dictionary or orientation failed')
        for guard in ('optimal_moser_cover_proved','competitive_moser_bound_proved',
                      'finite_catalog_failure_is_counterexample','lean_machine_checked'):
            need(receipt[guard] is False,'unsupported conclusion '+guard)
        need(receipt['note']==NOTE,'caveat altered')
        return Verification(True,'ACCEPTED_'+status,
            f'{len(expected)}/{processed} certified pathwise placements out of {count}; '
            f'{len(pts)} exact M1 vertex witnesses; epsilon={eps}; orientation={policy}; noncompetitive')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError) as exc:
        return Verification(False,'REJECTED',str(exc)[:250])
