"""Independent W7 exact checker; no imports from W7 producer/core.

Recomputes the baseline W5 proof, the complete facet-slack ledger, all
candidate geometry, each greedy area choice, and the optimized W5 proof.
No trust placed in stored area, trace, source SHA, slack, or status labels.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from . import moser_w5_checker as w5c, moser_w3_checker as w3c
from . import moser_w1_checker as w1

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

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(cond,msg):
    if not cond:raise ValueError(msg)


def fields(obj,expected):
    require(type(obj) is dict and set(obj)==set(expected),'exact schema fields mismatch')


def dot(a,p):return a[0]*p[0]+a[1]*p[1]


def support_values(poly):
    require(len(poly)==8,'expected exact eight-edge polygon')
    values=[]
    for j,n in enumerate(NORMALS):
        v=dot(n,poly[j]);require(dot(n,poly[(j+1)%8])==v and all(dot(n,p)<=v for p in poly),
                               'facet normal/order changed')
        values.append(v)
    return tuple(values)


def solve(a,aa,b,bb):
    d=a[0]*b[1]-a[1]*b[0]
    require(d!=0,'parallel lines')
    return ((aa*b[1]-a[1]*bb)/d,(a[0]*bb-aa*b[0])/d)


def new_geometry(support,steps,denom):
    require(len(steps)==8 and all(type(x) is int and x>=0 for x in steps),
            'noncanonical facet count')
    h=[support[j]-F(steps[j],denom) for j in range(8)]
    pts=tuple(solve(NORMALS[(i-1)%8],h[(i-1)%8],NORMALS[i],h[i]) for i in range(8))
    for i,n in enumerate(NORMALS):
        require(dot(n,pts[i])==h[i] and dot(n,pts[(i+1)%8])==h[i] and
                all(dot(n,p)<=h[i] for p in pts),'polygon facet missing or redundant')
    check,area=w1.convex_polygon([[str(x),str(y)] for x,y in pts])
    require(check==pts,'geometry changed in canonicalization')
    return pts,area


def center(steps,denom):
    return (F(steps[6]-steps[2],2*denom),F(steps[0]-steps[4],2*denom))


def slack_from_parent(parent,poly,cells,n,q,paths):
    support=support_values(poly)
    eps=F(1,2*n)+q
    out=[None]*8
    rows=parent['placements']
    require(type(rows) is list and len(rows)==len(paths),'parent path count changed')
    for index,row in enumerate(rows):
        require(row['path_index']==index,'parent path selection order changed')
        j=row['angle_cell_index']
        t,h,hand=cells[j]
        (tx,ty),mids=w5c.midpoint_pose(paths[index],t,hand,poly)
        require(row['translation']==[str(tx),str(ty)],'W5 midpoint translation inconsistent')
        co,si=w5c.enclosures(t,h)
        for x,y in paths[index]:
            xbounds=w5c.negate_subtract(w5c.multiply_interval(co,x),
                                         w5c.multiply_interval(si,hand*y))
            ybounds=w5c.add2(w5c.multiply_interval(si,x),
                              w5c.multiply_interval(co,hand*y))
            xbounds=(xbounds[0]+tx,xbounds[1]+tx)
            ybounds=(ybounds[0]+ty,ybounds[1]+ty)
            for k,normal in enumerate(NORMALS):
                upper=w5c.add2(w5c.multiply_interval(xbounds,normal[0]),
                                w5c.multiply_interval(ybounds,normal[1]))[1]
                remainder=support[k]-upper-eps*(abs(normal[0])+abs(normal[1]))
                if out[k] is None or remainder<out[k]:out[k]=remainder
    require(all(s is not None and s>=0 for s in out),'W6 base slack invalid')
    return support,tuple(out)


def trial(steps,denom,max_per,slack,support,base_area):
    if len(steps)!=8 or any(type(k) is not int or not 0<=k<=max_per for k in steps):
        return None
    c=center(steps,denom)
    for i,normal in enumerate(NORMALS):
        if F(steps[i],denom)+dot(normal,c)>slack[i]:return None
    try:pts,area=new_geometry(support,steps,denom)
    except (ValueError,TypeError,ZeroDivisionError):return None
    if area<=0 or area>base_area:return None
    return pts,area,c


def reproduce(source,base,slack,area):
    budget=source['max_moves'];max_per=source['max_offset_steps'];den=source['offset_denominator']
    steps=[0]*8;trace=[];current=area
    for i in range(budget):
        candidates=[]
        for j in range(8):
            candidate=steps.copy();candidate[j]+=1
            ok=trial(candidate,den,max_per,slack,base,area)
            if ok is not None and ok[1]<current:
                candidates.append((ok[1],j,candidate))
        if not candidates:break
        current,j,steps=min(candidates,key=lambda x:(x[0],x[1]))
        trace.append({'move_number':i+1,'facet_index':j,
                      'offset_steps':steps.copy(),'area_exact':str(current)})
    after=trial(steps,den,max_per,slack,base,area)
    require(after is not None and after[1]==current,'replayed optimizer final geometry differs')
    more=any(trial(steps[:i]+[steps[i]+1]+steps[i+1:],den,max_per,slack,base,area)
             is not None for i in range(8))
    reason='BUDGET_EXHAUSTED' if len(trace)==budget and more else 'NO_FEASIBLE_IMPROVING_UNIT_STEP'
    return trace,steps,after,reason


def verify(rec):
    try:
        fields(rec,{'schema','scope','bridge','source','source_sha256',
                    'parent_w5_certificate_sha256','parent_w5_certificate',
                    'eight_facet_normals','baseline_support_exact','certified_base_facet_slack_exact',
                    'search_trace','chosen_offset_steps','search_terminal_reason',
                    'center_shift_exact','new_container_polygon','base_area_exact',
                    'new_area_exact','area_reduction_exact','area_reduction_fraction',
                    'optimized_w5_certificate','outcome',
                    'all_original_interval_placements_transportable',
                    'w5_exhaustive_finite_dictionary_covered',
                    'se2_cover_certified_subject_to_w3_bridge','all_eight_facet_normals_fixed',
                    'global_moser_optimum_proved','new_competitive_moser_bound_proved',
                    'unrestricted_rotation_optimization_proved','lean_machine_checked','note'})
        require((rec['schema'],rec['scope'],rec['bridge'])==(SCHEMA,SCOPE,BRIDGE),
                'W7 scope or proof rule altered')
        src=rec['source']
        fields(src,{'id','parent_source_sha256','parent_certificate_sha256','offset_denominator',
                    'max_moves','max_offset_steps','search_policy'})
        require(type(src['id']) is str and
                re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,47}',src['id']) is not None,
                'bad source case id')
        require((src['parent_source_sha256'],src['parent_certificate_sha256'])==
                (PARENT_SOURCE_SHA,PARENT_CERT_SHA),'pinned W6 predecessor changed')
        require(type(src['offset_denominator']) is int and src['offset_denominator']==8192 and
                type(src['max_moves']) is int and 1<=src['max_moves']<=512 and
                type(src['max_offset_steps']) is int and 1<=src['max_offset_steps']<=96 and
                src['search_policy']=='GREEDY_EXACT_AREA_EIGHT_FACET_FIXED_W5_POSES',
                'W7 resource or optimizer specification changed')
        require(rec['source_sha256']==w3c.sha(src),'W7 source hash modified')
        parent=rec['parent_w5_certificate']
        require(w3c.sha(parent)==PARENT_CERT_SHA and
                rec['parent_w5_certificate_sha256']==PARENT_CERT_SHA,
                'pinned parent W5 proof differs')
        require(w3c.sha(parent['source'])==PARENT_SOURCE_SHA,
                'pinned W6 source geometry differs')
        check=w5c.verify(parent)
        require(check.accepted and parent['outcome']=='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED' and
                parent['se2_cover_certified_subject_to_bridge'] is True,
                'baseline W5 certificate not independently accepted')
        poly,base_area,n,q,budget,policy,cells=w5c.read_source(parent['source'])
        paths=w3c.dictionary(n,q)
        require(n==2 and q==F(1,4) and budget>=len(paths) and policy=='SE2_ONLY' and
                all(hand==1 for _,_,hand in cells),'W7 parent corpus or motion changed')
        support,slack=slack_from_parent(parent,poly,cells,n,q,paths)
        require(rec['eight_facet_normals']==[[str(x),str(y)] for x,y in NORMALS] and
                rec['baseline_support_exact']==list(map(str,support)) and
                rec['certified_base_facet_slack_exact']==list(map(str,slack)),
                'source facet order or certified slack modified')
        trace,steps,(pts,area,shift),terminal=reproduce(src,support,slack,base_area)
        require(rec['search_trace']==trace and rec['chosen_offset_steps']==steps and
                rec['search_terminal_reason']==terminal,'coordinate descent trace or endpoint incorrect')
        require(rec['center_shift_exact']==list(map(str,shift)) and
                rec['new_container_polygon']==[[str(x),str(y)]for x,y in pts],
                'candidate polygon or center shift altered')
        # Independent sanity: new bounding-box center must equal the witness transport shift.
        require(shift==((max(x for x,y in pts)+min(x for x,y in pts))/2,
                        (max(y for x,y in pts)+min(y for x,y in pts))/2),
                'transport shift does not equal new geometric bounding center')
        require(area<base_area and len(set(steps))>1 and
                rec['base_area_exact']==str(base_area) and rec['new_area_exact']==str(area) and
                rec['area_reduction_exact']==str(base_area-area) and
                rec['area_reduction_fraction']==str((base_area-area)/base_area),
                'area descent or nonhomothetic condition invalid')
        child=rec['optimized_w5_certificate']
        require(type(child) is dict and child.get('source')=={
                **parent['source'],'container_polygon':[[str(x),str(y)]for x,y in pts]},
                'optimized W5 proof is not about reconstructed octagon')
        accepted=w5c.verify(child)
        require(accepted.accepted and child['outcome']=='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED' and
                child['se2_cover_certified_subject_to_bridge'] is True and
                child['covers_normalized_curve_class_subject_to_bridge'] is True,
                'optimized W5 global finite-dictionary verification failed')
        outcome=('CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP' if terminal=='NO_FEASIBLE_IMPROVING_UNIT_STEP'
                 else 'CERTIFIED_EIGHT_FACET_BUDGETED_DESCENT')
        require(rec['outcome']==outcome and
                all(rec[k] is True for k in ('all_original_interval_placements_transportable',
                   'w5_exhaustive_finite_dictionary_covered','se2_cover_certified_subject_to_w3_bridge',
                   'all_eight_facet_normals_fixed')) and
                all(rec[k] is False for k in ('global_moser_optimum_proved',
                   'new_competitive_moser_bound_proved','unrestricted_rotation_optimization_proved',
                   'lean_machine_checked')) and rec['note']==NOTE,
                'mathematical scope, outcome, or claim guard was elevated')
        return Verification(True,'ACCEPTED_'+outcome,
            f'{len(paths)} exhaustive SE2 finite paths; fixed eight normals; '
            f'{len(trace)} exact greedy steps; area {base_area} -> {area}; '
            'not a competitive or optimal Moser bound')
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,
            RecursionError) as e:
        return Verification(False,'REJECTED',str(e)[:260])
