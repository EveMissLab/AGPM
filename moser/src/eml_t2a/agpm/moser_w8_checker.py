"""Independent W8 checker: does not import W8 producer or W8 core.

Recomputes every accepted signed normal step from canonical exact fractions,
checks the inherited W7 -> W6 certified slack, and independently checks the
new full W5 Cayley-interval finite-net source/receipt. Unknown is not success.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from . import moser_w7_checker as w7c
from . import moser_w5_checker as w5c
from . import moser_w3_checker as w3c
from . import moser_w1_checker as w1c

SCHEMA='agpm-moser-w8-rational-normal-tilt-v1'
SCOPE='W7_PINNED_EIGHT_FACET_RATIONAL_NORMAL_TILTS_FIXED_W6_INTERVAL_POSES'
BRIDGE='W6_FACET_SLACK_W7_PINNED_PARENT_PLUS_EXACT_BBOX_PERTURBATION'
PARENT_REFERENCE_SHA='c4a78d19abb1035534eec6d2e50769738ff7c208055dd496f3449e16a78412b3'
PARENT_MAIN_SHA='4ec9921a46786c9b6d0f31c083334a79db5a879ce836fefc59638b5a14fafbb8'
NORMALS=((F(0),F(-1)),(F(1),F(-1)),(F(1),F(0)),(F(1),F(1)),
         (F(0),F(1)),(F(-1),F(1)),(F(-1),F(0)),(F(-1),F(-1)))
NOTE=('Exact rational direction tilts of eight active supporting lines; '
      'bounded greedy signed-grid search with fixed support RHS and the '
      'W6-selected complete SE2 Cayley intervals transported by bounding-center '
      'translation. Slack uses a conservative W6 coordinate box; W5 performs '
      'a second complete finite-dictionary check. This is not a continuous '
      'local optimum, a competitive Moser bound, or a Lean proof.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str

def require(condition,message):
    if not condition:raise ValueError(message)

def fields(value,names):
    require(type(value) is dict and set(value)==set(names),'noncanonical record fields')

def dot(u,v):return u[0]*v[0]+u[1]*v[1]

def num(s):
    require(type(s) is str and 1<=len(s)<=100,'rational field type invalid')
    a=F(s)
    require(str(a)==s and a.numerator.bit_length()<=512 and a.denominator.bit_length()<=512,
            'fraction is not bounded canonical rational')
    return a

def source_policy(s):
    fields(s,{'id','parent_w7_replay_sha256','parent_w7_main_certificate_sha256',
              'tilt_denominator','max_moves','max_abs_tilt_steps','search_policy'})
    require(type(s['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',s['id']) is not None,
            'source identifier invalid')
    require((s['parent_w7_replay_sha256'],s['parent_w7_main_certificate_sha256'])==
            (PARENT_REFERENCE_SHA,PARENT_MAIN_SHA),'parent evidence hash changed')
    require(type(s['tilt_denominator']) is int and s['tilt_denominator']==32768 and
            type(s['max_moves']) is int and 1<=s['max_moves']<=128 and
            type(s['max_abs_tilt_steps']) is int and 1<=s['max_abs_tilt_steps']<=48 and
            s['search_policy']=='GREEDY_EXACT_AREA_SIGNED_NORMAL_TILTS_FIXED_RHS',
            'resource/search contract changed')
    return s['tilt_denominator'],s['max_moves'],s['max_abs_tilt_steps']

def tilted_normals(steps,den):
    require(type(steps) in (list,tuple) and len(steps)==8 and
            all(type(k) is int for k in steps),'signed normal tilt vector invalid')
    return tuple((x-F(k,den)*y,y+F(k,den)*x) for (x,y),k in zip(NORMALS,steps))

def solve(a,A,b,B):
    det=a[0]*b[1]-a[1]*b[0]
    require(det!=0,'adjacent facet normals degenerate')
    return ((A*b[1]-a[1]*B)/det,(a[0]*B-A*b[0])/det)

def polygon(support,steps,den):
    n=tilted_normals(steps,den)
    pts=tuple(solve(n[(i-1)%8],support[(i-1)%8],n[i],support[i]) for i in range(8))
    pts2,area=w1c.convex_polygon([[str(x),str(y)] for x,y in pts])
    require(pts2==pts,'polygon changed under validation')
    for i,v in enumerate(n):
        require(dot(v,pts[i])==support[i] and dot(v,pts[(i+1)%8])==support[i]
                and all(dot(v,p)<=support[i] for p in pts),
                'inactive or invalid supporting line')
    return pts,area

def centre(pts):
    return ((min(x for x,y in pts)+max(x for x,y in pts))/2,
            (min(y for x,y in pts)+max(y for x,y in pts))/2)

def reconstruct_parent(main):
    base=tuple(num(s) for s in main['baseline_support_exact'])
    slack=tuple(num(s) for s in main['certified_base_facet_slack_exact'])
    steps=main['chosen_offset_steps']
    require(len(base)==len(slack)==len(steps)==8 and
            all(type(k) is int and k>=0 for k in steps),'W7 inherited geometry malformed')
    h=tuple(base[i]-F(steps[i],8192) for i in range(8))
    pts,area=polygon(h,[0]*8,32768)
    expected=tuple((num(x),num(y)) for x,y in main['new_container_polygon'])
    require(pts==expected and str(area)==main['new_area_exact'],
            'W7 inherited octagon mismatch')
    old=main['parent_w5_certificate']['source']['container_polygon']
    older=tuple((num(x),num(y)) for x,y in old)
    bx=max(abs(x) for x,y in older);by=max(abs(y) for x,y in older)
    require(bx>0 and by>0 and min(slack)>=0,'parent bound invalid')
    return base,slack,h,(bx,by),pts,area

def eval_candidate(steps,den,cap,base,slack,h,bounds,initial_area):
    if len(steps)!=8 or any(type(k) is not int or abs(k)>cap for k in steps):return None
    try:p,a=polygon(h,steps,den)
    except (ValueError,ZeroDivisionError,TypeError):return None
    if not F(0)<a<=initial_area:return None
    c=centre(p); normals=tilted_normals(steps,den)
    bx,by=bounds
    residual=[]
    for i,(v,old) in enumerate(zip(normals,NORMALS)):
        diff=(v[0]-old[0],v[1]-old[1])
        upper=(base[i]-slack[i]-F(1,2)*(abs(old[0])+abs(old[1]))
               +abs(diff[0])*bx+abs(diff[1])*by
               +dot(v,c)+F(1,2)*(abs(v[0])+abs(v[1])))
        remaining=h[i]-upper
        if remaining<0:return None
        residual.append(remaining)
    return p,a,c,tuple(residual)

def independent_replay(s,parent):
    den,moves,cap=source_policy(s)
    base,slack,h,bounds,old,initial_area=reconstruct_parent(parent)
    steps=[0]*8;trace=[];current=initial_area
    for _ in range(moves):
        options=[]
        for j in range(8):
            for direction in (-1,1):
                nxt=steps.copy();nxt[j]+=direction
                trial=eval_candidate(nxt,den,cap,base,slack,h,bounds,initial_area)
                if trial is not None and trial[1]<current:
                    options.append((trial[1],j,direction,nxt))
        if not options:break
        current,j,direction,steps=min(options,key=lambda item:item[:3])
        trace.append({'move_number':len(trace)+1,'facet_index':j,
                      'direction':direction,'signed_tilt_steps':steps.copy(),
                      'area_exact':str(current)})
    final=eval_candidate(steps,den,cap,base,slack,h,bounds,initial_area)
    require(final is not None and final[1]==current,'unreproducible W8 geometry')
    more=False
    for j in range(8):
        for direction in (-1,1):
            nxt=steps.copy();nxt[j]+=direction
            trial=eval_candidate(nxt,den,cap,base,slack,h,bounds,initial_area)
            if trial is not None and trial[1]<current:more=True
    reason='BUDGET_EXHAUSTED' if len(trace)==moves and more else 'NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR'
    return base,slack,h,bounds,old,initial_area,steps,trace,final,reason

def verify(rec):
    try:
        fields(rec,{'schema','scope','bridge','source','source_sha256',
            'parent_w7_main_certificate_sha256','parent_w7_main_certificate',
            'original_normals_exact','fixed_support_rhs_exact','certified_w6_slack_exact',
            'w6_bounding_abs_exact','search_trace','chosen_signed_tilt_steps',
            'search_terminal_reason','tilted_normals_exact','baseline_polygon',
            'new_container_polygon','bbox_center_exact','exact_facet_residuals',
            'base_area_exact','new_area_exact','area_reduction_exact',
            'area_reduction_fraction','optimized_w5_certificate','outcome',
            'all_original_interval_placements_transportable',
            'w5_exhaustive_finite_dictionary_covered',
            'se2_cover_certified_subject_to_w3_bridge','eight_facets_remain_active',
            'normals_no_longer_fixed','global_moser_optimum_proved',
            'new_competitive_moser_bound_proved','continuous_direction_local_optimum_proved',
            'lean_machine_checked','note'})
        require((rec['schema'],rec['scope'],rec['bridge'])==(SCHEMA,SCOPE,BRIDGE),
                'schema/scope/bridge changed')
        src=rec['source'];den,moves,cap=source_policy(src)
        require(rec['source_sha256']==w3c.sha(src),'source digest mismatch')
        parent=rec['parent_w7_main_certificate']
        require(w3c.sha(parent)==PARENT_MAIN_SHA and
                rec['parent_w7_main_certificate_sha256']==PARENT_MAIN_SHA,
                'parent W7 certificate not pinned')
        check=w7c.verify(parent)
        require(check.accepted and parent['outcome']=='CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP',
                'independent W7 verification failed')
        base,slack,h,bounds,old,old_area,counts,trace,(pts,area,c,residual),terminal=independent_replay(src,parent)
        require(rec['original_normals_exact']==[[str(x),str(y)] for x,y in NORMALS] and
                rec['fixed_support_rhs_exact']==list(map(str,h)) and
                rec['certified_w6_slack_exact']==list(map(str,slack)) and
                rec['w6_bounding_abs_exact']==list(map(str,bounds)),
                'inherited geometry/slack changed')
        require(rec['search_trace']==trace and rec['chosen_signed_tilt_steps']==counts and
                rec['search_terminal_reason']==terminal,'signed normal search not reproduced')
        require(rec['tilted_normals_exact']==[[str(x),str(y)]for x,y in tilted_normals(counts,den)] and
                rec['baseline_polygon']==[[str(x),str(y)] for x,y in old] and
                rec['new_container_polygon']==[[str(x),str(y)] for x,y in pts] and
                rec['bbox_center_exact']==list(map(str,c)) and
                rec['exact_facet_residuals']==list(map(str,residual)),
                'normal, polygon, center or facet margins altered')
        require(area<old_area and any(counts) and
                rec['base_area_exact']==str(old_area) and rec['new_area_exact']==str(area) and
                rec['area_reduction_exact']==str(old_area-area) and
                rec['area_reduction_fraction']==str((old_area-area)/old_area),
                'no strict exact area improvement')
        child=rec['optimized_w5_certificate']
        require(type(child) is dict and child.get('source')=={
                    **parent['optimized_w5_certificate']['source'],
                    'container_polygon':[[str(x),str(y)] for x,y in pts]},
                'new W5 source differs from certified rotated polygon')
        c5=w5c.verify(child)
        require(c5.accepted and child['outcome']=='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED' and
                child['se2_cover_certified_subject_to_bridge'] is True and
                child['covers_normalized_curve_class_subject_to_bridge'] is True,
                'full W5 SE2 finite-net certificate rejected')
        wanted=('CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP'
                if terminal=='NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR'
                else 'CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT')
        require(rec['outcome']==wanted and
                all(rec[k] is True for k in (
                  'all_original_interval_placements_transportable',
                  'w5_exhaustive_finite_dictionary_covered',
                  'se2_cover_certified_subject_to_w3_bridge',
                  'eight_facets_remain_active','normals_no_longer_fixed')) and
                all(rec[k] is False for k in (
                  'global_moser_optimum_proved','new_competitive_moser_bound_proved',
                  'continuous_direction_local_optimum_proved','lean_machine_checked')) and
                rec['note']==NOTE,
                'scope/outcome guard escalated without proof')
        return Verification(True,'ACCEPTED_'+wanted,
                f'{len(trace)} signed rational normal moves, '
                f'exact area {old_area} -> {area}; W5 rechecked all 1089 SE2 paths; '
                'not a continuous or global Moser optimum')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            RecursionError,AssertionError) as e:
        return Verification(False,'REJECTED',str(e)[:280])
