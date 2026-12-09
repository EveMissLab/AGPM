"""Independent W6 exact checker: never imports the W6 producer or core.

Uses the independently audited W5 checker for interval half-plane reasoning,
and the independent W3 enumerator.  It does not trust reported search steps,
W5 certificates, statuses, areas, or source fingerprints.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from . import moser_w5_checker as w5c
from . import moser_w3_checker as w3c

SCHEMA='agpm-moser-w6-dyadic-area-threshold-v1'
SCOPE='PINNED_W5_OCTAGON_FIXED_CAYLEY_CATALOG_SE2_DYADIC_SCALE'
BRIDGE='W5_EXHAUSTIVE_INTERVAL_MOTION_PLUS_MONOTONE_CENTERED_CONVEX_HOMOTHETY'
BASE_SOURCE_SHA='48aaaa380703d8ad8023c18b3eb3496101c80202974538cc708feb33209061da'
NOTE=('Only a dyadic scale threshold within one pinned W5 octagon, its fixed '
      'four-angle-cell catalog and canonical midpoint-centered translations. '
      'A failed scale means catalog/translation failure, not impossibility of '
      'placement. The analytic W3 chord-rounding bridge is not Lean-checked; '
      'the Python W5 checker is not a Lean kernel. No competitive bound or '
      'Moser optimum is claimed.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def need(condition,message):
    if not condition:raise ValueError(message)


def exact_fields(obj,fields):
    need(type(obj) is dict and set(obj)==set(fields),'W6 schema fields mismatch')


def evaluate(poly,cells,paths,eps,numerator):
    k=F(numerator,1024)
    polygon=tuple((k*x,k*y) for x,y in poly)
    _,area=w5c.read_source({'id':'assessment','container_polygon':[[str(x),str(y)]for x,y in polygon],
        'mesh_intervals':2,'grid_step':'1/4','path_budget':2000,
        'curve_class':w3c.CURVE_CLASS,'tube_metric':w3c.TUBE_METRIC,
        'orientation_policy':'SE2_ONLY',
        'angle_cells':[{'half_angle_center':str(t),'half_angle_radius':str(h),
                        'handedness':hand}for t,h,hand in cells]})[:2]
    # The parsed area is returned by convex_polygon in W5's independent reader.
    for index,path in enumerate(paths):
        if not any(w5c.halfplane_maximum(path,cell,polygon,eps)[2]<=0 for cell in cells):
            return {'numerator':numerator,'area_exact':str(area),'catalog_complete':False,
                    'first_catalog_gap_path':index,'checked_paths':index+1}
    return {'numerator':numerator,'area_exact':str(area),'catalog_complete':True,
            'first_catalog_gap_path':None,'checked_paths':len(paths)}


def verify(receipt):
    try:
        exact_fields(receipt,{'schema','scope','bridge','source','source_sha256',
             'base_source_sha256','bracket_lower','bracket_upper','bisection_trials',
             'final_failing_numerator','final_passing_numerator',
             'dyadic_threshold_located','baseline_area_exact','best_area_exact',
             'area_reduction_exact','area_reduction_fraction_of_baseline',
             'best_w5_certificate','outcome','se2_curves_covered_subject_to_w3_bridge',
             'all_geometries_proved_optimal','new_competitive_moser_bound_proved',
             'finite_catalog_failure_is_moser_counterexample','lean_machine_checked','note'})
        need((receipt['schema'],receipt['scope'],receipt['bridge'])==(SCHEMA,SCOPE,BRIDGE),
             'W6 unsupported schema, scope, bridge')
        s=receipt['source']
        exact_fields(s,{'id','base_w5_source','scale_denominator','lower_numerator',
                        'upper_numerator','max_bisections'})
        need(type(s['id']) is str and s['id'] and len(s['id'])<=48 and
             all(z.isascii() and (z.islower() or z.isdigit() or z in '-_') for z in s['id']) and
             (s['id'][0].islower() or s['id'][0].isdigit()),'invalid case id')
        raw=s['base_w5_source']
        need(w3c.sha(raw)==BASE_SOURCE_SHA and receipt['base_source_sha256']==BASE_SOURCE_SHA,
             'pinned W5 source changed')
        need(receipt['source_sha256']==w3c.sha(s),'W6 source fingerprint changed')
        poly,base_area,n,q,budget,policy,cells=w5c.read_source(raw)
        paths=w3c.dictionary(n,q)
        need(n==2 and q==F(1,4) and budget>=len(paths) and policy=='SE2_ONLY' and
             all(hand==1 for _,_,hand in cells),'W6 base requires complete SE2 dictionary')
        need(min(v[0] for v in poly)+max(v[0] for v in poly)==0 and
             min(v[1] for v in poly)+max(v[1] for v in poly)==0,
             'source container bounding center must be zero')
        need(all((poly[(i+1)%len(poly)][0]-poly[i][0])*(-poly[i][1])-
                 (poly[(i+1)%len(poly)][1]-poly[i][1])*(-poly[i][0])>0
                 for i in range(len(poly))),'origin not in polygon interior')
        denom=s['scale_denominator'];lo=s['lower_numerator'];hi=s['upper_numerator'];steps=s['max_bisections']
        need(type(denom) is int and denom==1024 and type(lo) is int and type(hi) is int and
             type(steps) is int and 0<lo<hi==denom and 2<=steps<=10,
             'bad exact scale bracket/budget')
        eps=F(1,2*n)+q
        lrec=evaluate(poly,cells,paths,eps,lo)
        hrec=evaluate(poly,cells,paths,eps,hi)
        need(receipt['bracket_lower']==lrec and receipt['bracket_upper']==hrec and
             not lrec['catalog_complete'] and hrec['catalog_complete'],
             'bracket endpoint proof untrusted')
        initial_lo=lo;initial_hi=hi
        expected=[]
        for _ in range(steps):
            if hi-lo<=1:break
            mid=(hi+lo)//2
            e=evaluate(poly,cells,paths,eps,mid)
            expected.append(e)
            if e['catalog_complete']:hi=mid
            else:lo=mid
        need(type(receipt['bisection_trials']) is list and
             receipt['bisection_trials']==expected,'bisection trace modified or steps skipped')
        need(type(receipt['final_failing_numerator']) is int and
             type(receipt['final_passing_numerator']) is int and
             receipt['final_failing_numerator']==lo and
             receipt['final_passing_numerator']==hi and
             receipt['dyadic_threshold_located'] is (hi-lo==1),
             'final dyadic scale or threshold promotion invalid')
        new_area=base_area*F(hi*hi,denom*denom)
        need(receipt['baseline_area_exact']==str(base_area) and
             receipt['best_area_exact']==str(new_area) and
             receipt['area_reduction_exact']==str(base_area-new_area) and
             receipt['area_reduction_fraction_of_baseline']==str((base_area-new_area)/base_area) and
             0<new_area<base_area,'claimed exact area improvement invalid')
        sub=receipt['best_w5_certificate']
        checked=w5c.verify(sub)
        need(checked.accepted and sub['outcome']=='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED'
             and sub['se2_cover_certified_subject_to_bridge'] is True and
             sub['covers_normalized_curve_class_subject_to_bridge'] is True,
             'embedded W5 exhaustive SE2 proof fails')
        implied={**raw,'container_polygon':[[str(F(hi,denom)*x),str(F(hi,denom)*y)]for x,y in poly]}
        need(sub['source']==implied,'embedded W5 source is not selected polygon')
        label='CERTIFIED_FIXED_CATALOG_DYADIC_THRESHOLD' if hi-lo==1 else 'CERTIFIED_AREA_IMPROVEMENT_GRID_INCOMPLETE'
        need(receipt['outcome']==label and
             receipt['se2_curves_covered_subject_to_w3_bridge'] is True and
             all(receipt[x] is False for x in ('all_geometries_proved_optimal',
                 'new_competitive_moser_bound_proved',
                 'finite_catalog_failure_is_moser_counterexample','lean_machine_checked'))
             and receipt['note']==NOTE,'claim scope or safety guard was elevated')
        return Verification(True,'ACCEPTED_'+label,
             f'area {base_area} -> {new_area}; {len(paths)} W5 SE2 paths; '
             f'dyadic bracket {lo}/{denom}, {hi}/{denom}; '
             'limited fixed catalog only, not Moser optimality')
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,RecursionError) as exc:
        return Verification(False,'REJECTED',str(exc)[:280])
