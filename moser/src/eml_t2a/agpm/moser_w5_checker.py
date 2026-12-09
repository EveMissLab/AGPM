"""AGPM-Moser W5 independent exact verifier.

Never imports W5 producer or W5 core.  Reconstructs the W3 dictionary through
its independent checker; recomputes all Cayley enclosures and every inequality
for all real parameters in selected closed angle cells.  Midpoint AGPM-M1
witnesses and interval proofs are distinct evidence types.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from . import moser_w1_checker as w1
from . import moser_w3_checker as w3c
from .m1_checker import verify_certificate

SCHEMA='agpm-moser-w5-convex-polygon-cayley-interval-v1'
SCOPE='BOUNDED_RATIONAL_CONVEX_POLYGON_FINITE_NET_CAYLEY_ROTATION_INTERVALS'
BRIDGE='W3_CHORD_ROUNDING_PLUS_EXACT_CAYLEY_INTERVAL_HALFPLANE_EROSION'
NOTE=('Exact Cayley intervals certify every real t within each selected cell, '
      'not all SO(2) angles. AGPM-M1 witnesses certify cell midpoints only; '
      'the separate rational interval checker certifies whole cells. '
      'W3 chord-rounding analytic lemma remains outside Lean. '
      'No optimum, competitive new bound, or catalog-impossibility claim.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(ok,msg):
    if not ok:raise ValueError(msg)


def shape(value,names):
    require(type(value) is dict and set(value)==set(names),'W5 exact schema fields mismatch')


def read_source(raw):
    shape(raw,{'id','container_polygon','mesh_intervals','grid_step','path_budget',
               'curve_class','tube_metric','orientation_policy','angle_cells'})
    require(type(raw['id']) is str and
            re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,47}',raw['id']) is not None,
            'bad source identifier')
    polygon,area=w1.convex_polygon(raw['container_polygon'])
    n=raw['mesh_intervals']; budget=raw['path_budget']
    require(type(n) is int and 1<=n<=3,'bad mesh resolution')
    require(type(budget) is int and 1<=budget<=20000,'invalid dictionary budget')
    q=w1.num(raw['grid_step'])
    require(q.numerator==1 and 2<=q.denominator<=8,'unsupported rational step')
    require(raw['curve_class']==w3c.CURVE_CLASS and raw['tube_metric']==w3c.TUBE_METRIC,
            'changed curve class or tube metric')
    policy=raw['orientation_policy']
    require(policy in ('SE2_ONLY','E2_ALLOWED'),'unsupported isometry policy')
    catalog=raw['angle_cells']
    require(type(catalog) is list and 1<=len(catalog)<=32,'bad angle catalog length')
    cells=[]
    for rec in catalog:
        shape(rec,{'half_angle_center','half_angle_radius','handedness'})
        t=w1.num(rec['half_angle_center']); h=w1.num(rec['half_angle_radius']);hand=rec['handedness']
        require(F(0)<h<=F(1,64) and -2<=t-h and t+h<=2,'angle bounds invalid')
        require(type(hand) is int and hand in (-1,1) and
                not(policy=='SE2_ONLY' and hand==-1),'reflection policy violated')
        require((t,h,hand) not in cells,'duplicate angle cell')
        cells.append((t,h,hand))
    return polygon,area,n,q,budget,policy,tuple(cells)


def enclosures(t,h):
    """Independent rational hull of Cayley functions on a closed t interval."""
    left=t-h;right=t+h
    lowsq=F(0) if left<=0<=right else min(left*left,right*right)
    highsq=max(left*left,right*right)
    dlo,dhi=1+lowsq,1+highsq
    def ratio(nlo,nhi):
        vals=[nlo/dlo,nlo/dhi,nhi/dlo,nhi/dhi]
        return (min(vals),max(vals))
    return ratio(1-highsq,1-lowsq),ratio(2*left,2*right)


def multiply_interval(bounds,k):
    a=k*bounds[0];b=k*bounds[1]
    return min(a,b),max(a,b)


def add2(a,b):return (a[0]+b[0],a[1]+b[1])


def negate_subtract(a,b):return (a[0]-b[1],a[1]-b[0])


def midpoint_pose(path,t,hand,poly):
    divisor=1+t*t
    cc=(1-t*t)/divisor;ss=2*t/divisor
    mid=[]
    for x,y in path:
        mid.append((cc*x-hand*ss*y,ss*x+hand*cc*y))
    bx=[x for x,y in mid];by=[y for x,y in mid]
    allx=[x for x,y in poly];ally=[y for x,y in poly]
    sx=(min(allx)+max(allx)-min(bx)-max(bx))/2
    sy=(min(ally)+max(ally)-min(by)-max(by))/2
    return (sx,sy),tuple((x+sx,y+sy) for x,y in mid)


def halfplane_maximum(path,cell,poly,epsilon):
    """Check all closed rational t in this cell, not just endpoints."""
    t,h,hand=cell
    cosine,sine=enclosures(t,h)
    translation,mids=midpoint_pose(path,t,hand,poly)
    tx,ty=translation
    maximum=None
    for x,y in path:
        xx=negate_subtract(multiply_interval(cosine,x),multiply_interval(sine,hand*y))
        yy=add2(multiply_interval(sine,x),multiply_interval(cosine,hand*y))
        xx=(xx[0]+tx,xx[1]+tx)
        yy=(yy[0]+ty,yy[1]+ty)
        for j,(ax,ay) in enumerate(poly):
            bx,by=poly[(j+1)%len(poly)]
            dx=bx-ax;dy=by-ay
            # dy*x - dx*y + dx*ay - dy*ax + eps*(|dx|+|dy|) <= 0
            val=add2(multiply_interval(xx,dy),multiply_interval(yy,-dx))
            bound=val[1]+dx*ay-dy*ax+epsilon*(abs(dx)+abs(dy))
            maximum=bound if maximum is None or bound>maximum else maximum
    return translation,mids,maximum


def verify(receipt):
    try:
        shape(receipt,{'schema','scope','bridge','source','source_sha256','dictionary',
                       'container_area_exact','trig_enclosures','placements',
                       'unplaced_path_indices','m1_midpoint_witnesses',
                       'agpm_m1_midpoint_witness_count','outcome',
                       'all_selected_rotation_intervals_verified',
                       'covers_normalized_curve_class_subject_to_bridge',
                       'reflection_used','se2_cover_certified_subject_to_bridge',
                       'e2_cover_certified_subject_to_bridge','optimal_moser_proved',
                       'competitive_new_moser_bound_proved',
                       'finite_catalog_failure_is_counterexample',
                       'lean_machine_checked','note'})
        require(receipt['schema']==SCHEMA and receipt['scope']==SCOPE and
                receipt['bridge']==BRIDGE,'schema/scope/bridge not approved')
        source=receipt['source']
        poly,area,n,q,budget,policy,cells=read_source(source)
        require(receipt['source_sha256']==w3c.sha(source),'source fingerprint mismatch')
        require(receipt['container_area_exact']==str(area),'exact polygon area mismatch')
        dict_paths=w3c.dictionary(n,q)
        total=len(dict_paths);processed=min(total,budget)
        eps=F(1,2*n)+q
        record=receipt['dictionary']
        shape(record,{'total_paths','processed_paths','all_paths_sha256',
                      'prefix_sha256','epsilon','exhausted',
                      'rounded_paths_not_assumed_unit_length'})
        require(type(record['total_paths']) is int and record['total_paths']==total and
                type(record['processed_paths']) is int and record['processed_paths']==processed,
                'incorrect dictionary counts')
        require(record['all_paths_sha256']==w3c.sha(w3c.marshal(dict_paths)) and
                record['prefix_sha256']==w3c.sha(w3c.marshal(dict_paths[:processed])),
                'dictionary does not match independent exact enumeration')
        exhausted=processed==total
        require(record['epsilon']==str(eps) and record['exhausted'] is exhausted and
                record['rounded_paths_not_assumed_unit_length'] is True,
                'incorrect rounding bound or exhaustion')
        encl=receipt['trig_enclosures']
        require(type(encl) is list and len(encl)==len(cells),'missing trig cells')
        for item,(t,h,hand) in zip(encl,cells):
            shape(item,{'t_lower','t_upper','cos_lower','cos_upper',
                        'sin_lower','sin_upper','handedness'})
            cc,ss=enclosures(t,h)
            require(item=={'t_lower':str(t-h),'t_upper':str(t+h),
                           'cos_lower':str(cc[0]),'cos_upper':str(cc[1]),
                           'sin_lower':str(ss[0]),'sin_upper':str(ss[1]),
                           'handedness':hand},'trigonometric enclosure forged')
        placements=[]; missing=[];used_points=set()
        for i,path in enumerate(dict_paths[:processed]):
            for j,cell in enumerate(cells):
                tr,mid,residual=halfplane_maximum(path,cell,poly,eps)
                if residual<=0:
                    placements.append((i,j,tr,mid,residual))
                    used_points.update(mid)
                    break
            else:
                missing.append(i)
        sorted_points=tuple(sorted(used_points))
        point_index={p:i for i,p in enumerate(sorted_points)}
        rows=receipt['placements']
        require(type(rows) is list and len(rows)==len(placements),'path placement missing or duplicated')
        for row,(i,j,tr,mid,residual) in zip(rows,placements):
            shape(row,{'path_index','angle_cell_index','translation','midpoint_vertex_indices',
                       'worst_case_halfplane_upper'})
            require(type(row['path_index']) is int and row['path_index']==i and
                    type(row['angle_cell_index']) is int and row['angle_cell_index']==j and
                    row['translation']==[str(v) for v in tr] and
                    type(row['midpoint_vertex_indices']) is list and
                    all(type(k) is int for k in row['midpoint_vertex_indices']) and
                    row['midpoint_vertex_indices']==[point_index[p] for p in mid] and
                    row['worst_case_halfplane_upper']==str(residual),
                    'continuous interval or midpoint placement altered')
        require(type(receipt['unplaced_path_indices']) is list and
                all(type(i) is int for i in receipt['unplaced_path_indices']) and
                receipt['unplaced_path_indices']==missing,'missing-path list altered')
        witnesses=receipt['m1_midpoint_witnesses']
        require(type(witnesses) is list and len(witnesses)==len(sorted_points),
                'AGPM-M1 midpoint witness list mismatch')
        formula=w3c.expected_formula(poly,eps)
        for witness,(x,y) in zip(witnesses,sorted_points):
            shape(witness,{'point','m1_witness'})
            require(witness['point']==[str(x),str(y)],'point index forged')
            cert=witness['m1_witness']
            require(type(cert) is dict and cert.get('claim')=='WITNESS_PROVED' and
                    cert.get('formula')==formula and cert.get('witness')==[str(x),str(y)] and
                    cert.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                      [str(y-F(1,4)),str(y+F(1,4))]],
                    'AGPM-M1 witness scope or formula forged')
            checked=verify_certificate(cert)
            require(checked.accepted and checked.verdict=='ACCEPTED_WITNESS_PROVED',
                    'independent AGPM-M1 checker rejected midpoint')
        require(type(receipt['agpm_m1_midpoint_witness_count']) is int and
                receipt['agpm_m1_midpoint_witness_count']==len(witnesses),
                'AGPM-M1 count wrong')
        complete=exhausted and not missing
        reflected=any(cells[j][2]==-1 for _,j,*_ in placements)
        status=('NOT_EXHAUSTED' if not exhausted else
                'FINITE_ANGLE_CATALOG_INSUFFICIENT' if missing else
                'EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED')
        require(receipt['outcome']==status and
                receipt['all_selected_rotation_intervals_verified'] is True and
                receipt['covers_normalized_curve_class_subject_to_bridge'] is complete and
                receipt['reflection_used'] is reflected and
                receipt['se2_cover_certified_subject_to_bridge'] is (complete and not reflected) and
                receipt['e2_cover_certified_subject_to_bridge'] is complete,
                'claim promotion / E2-SE2 / exhaustion inconsistent')
        for guard in ('optimal_moser_proved','competitive_new_moser_bound_proved',
                      'finite_catalog_failure_is_counterexample','lean_machine_checked'):
            require(receipt[guard] is False,'unsupported mathematical claim '+guard)
        require(receipt['note']==NOTE,'W5 proof caveat changed')
        return Verification(True,'ACCEPTED_'+status,
                f'{len(placements)}/{processed} paths in {total}, polygon edges={len(poly)}, '
                f'{len(witnesses)} M1 midpoint proofs, exact all-t interval inequalities; '
                'noncompetitive model')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,
            ZeroDivisionError,RecursionError) as exc:
        return Verification(False,'REJECTED',str(exc)[:250])
