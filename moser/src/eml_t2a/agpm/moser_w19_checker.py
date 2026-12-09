"""Producer-free W19 proof overhang and adaptive proposal verifier.

Trust: W16/W18 independent checkers + pinned original W15 assignment bytes
(check ORIGINAL W15 parent separately on Windows). Never trusts proposed
placement feasibility, smaller polygons, or advisory cost as CPU time.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product,combinations
from . import moser_w18_checker as p18
from .moser_w16_checker import digest

SCHEMA='agpm-moser-w19-bottleneck-atlas-v1'
SCOPE='CONDITIONAL_W15_SELECTION_W18_ENVELOPE_ADVISORY_ONLY'
P18='17b860511a18ae45370631fa04d7f45adb00b7cb43056ea28f6aa0883f65c62d'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
C18='90aced9c71914817b7351371acfb03312d590c5c'
MAP_SHA='492ae6765fd84a87b58c6111fc94c7510878a8046fae2d67054c7c7e7b4f30da'
PARENT_MAIN={677:'48c367b97db5cc9f6f0fd4966f1af043f7083cad7b77ae081c8303ba3892675f',
             40:'91a0c38bd76137cc37f94f6511c6b3fee9b84ad836f93f79dba0d4cfd20c4fa4'}
IDS=(0,8,16,24)
CELLS=((0,Q(-7,16384),Q(1,16384)),
       (8,Q(16377,16384),Q(1,16384)),
       (16,Q(-12295,16384),Q(1,16384)),
       (24,Q(12281,16384),Q(1,16384)))
GUARDS={'w15_original_replayed_inside_receipt':False,
        'all_paths_directly_placed_by_w19':False,
        'advisory_actions_are_feasible_placements':False,
        'new_common_container_area_proved':False,
        'new_moser_optimum_proved':False,
        'new_competitive_bound_proved':False,
        'all_se2_angles_exhausted':False,
        'lean_coq_checked':False,
        'runtime_speedup_measured':False}
NOTE=('An exact per-source-path/per-facet Cayley rounding overhang atlas, based '
      'on original W15 angle selection pinned by SHA and W18 independently '
      'rechecked uniform support bounds. Reports grid-tight local envelopes '
      'and counterwitnesses, complete source index coverage and deterministic '
      'hypothetical reassignment priorities. The proposed reassignment is NOT '
      'a proven placement; no new common convex cover, smaller area, world '
      'record or mathematical optimum follows. Original W15 motion/angle map '
      'and Git ancestry are checked by a SEPARATE Windows parent gate.')

CERT_FIELDS={'schema','scope','source','source_sha256','parent_w18_replay_sha256',
    'parent_w18_main_sha256','parent_w18_certificate','source_dictionary_total',
    'source_exclusions','original_full_retained','examined_paths','dictionary_exhausted',
    'angle_usage','facet_grid_bounds','path_atlas',
    'total_pathwise_envelope_overhang_exact','positive_actions_considered',
    'reported_actions','cost_proxy','claim','new_container_polygon',
    'new_container_area_exact','scope_guards','note'}
SOURCE_FIELDS={'id','parent_w18_replay_sha256','parent_w18_commit',
    'parent_w15_replay_sha256','parent_w16_replay_sha256','source_paths_prefix',
    'local_grid_bits','w15_original_angle_map_hex','max_actions_reported','adaptive_policy'}
FACET_FIELDS={'facet_index','normal_exact','uniform_bound_exact',
              'cells','binding_cells','cell_savings_exact'}
CELL_FIELDS={'cell_index','local_numerator','local_bound_exact','previous_grid_counterexample'}
COUNTER_FIELDS={'sign_x','sign_y','parameter_exact','negative_gap_exact'}
PATH_FIELDS={'path_index','angle_cell_index','facet_potential_mask','sum_individual_envelope_savings_exact'}
ACTION_FIELDS={'facet_index','reassignment_cells','affected_paths','hypothetical_envelope_gain_exact',
               'gain_per_affected_path_exact','target_policy'}
COST_FIELDS={'local_cell_quadratic_obligations','path_facet_lookups',
             'hypothetical_actions_compared','claimed_cpu_time_or_speedup'}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    verdict:str
    detail:str


def require(x,msg):
    if not x:raise ValueError(msg)


def exact(x):
    require(type(x) is str and 1<=len(x)<=220,'noncanonical rational type')
    v=Q(x)
    require(str(v)==x and max(v.numerator.bit_length(),v.denominator.bit_length())<=512,
            'noncanonical / oversized rational')
    return v


def members(x,keys):require(type(x) is dict and set(x)==keys,'schema fields invalid')


def qmin(a,b,c,l,r):
    # Independent quadratic evaluation, no W19 or W18 producer imports.
    ans=[(a*l*l+b*l+c,l),(a*r*r+b*r+c,r)]
    if a>0:
        stationary=-b/(2*a)
        if l<=stationary<=r:
            ans.append((c-b*b/(4*a),stationary))
    return min(ans)


def polynomial_gap(normal,k,cell,sx,sy):
    x,y=normal
    a=k+sx*x+sy*y
    b=2*(sy*x-sx*y)
    c=k-sx*x-sy*y
    _,t,h=cell
    return qmin(a,b,c,t-h,t+h)


def signed_value(normal,k,t,sx,sy):
    nx,ny=normal
    return k*(1+t*t)-sx*(nx*(1-t*t)+2*ny*t)-sy*(ny*(1-t*t)-2*nx*t)


def rank_schedule(facets,usage):
    active=tuple(i for i in IDS if usage[str(i)]>0)
    choices=[]
    for face,facet in enumerate(facets):
        d={c['cell_index']:exact(c['local_bound_exact']) for c in facet['cells']}
        uniform=exact(facet['uniform_bound_exact'])
        for cnt in (1,2):
            for removed in combinations(active,cnt):
                other=[d[z] for z in active if z not in removed]
                if not other:continue
                improvement=(uniform-max(other))/8
                if improvement<=0:continue
                impacted=sum(usage[str(z)] for z in removed)
                choices.append({'facet_index':face,'reassignment_cells':list(removed),
                    'affected_paths':impacted,
                    'hypothetical_envelope_gain_exact':str(improvement),
                    'gain_per_affected_path_exact':str(improvement/impacted),
                    'target_policy':'SEARCH_ALTERNATE_SE2_CERTIFIED_PLACEMENTS_FIRST'})
    choices.sort(key=lambda a:(-exact(a['gain_per_affected_path_exact']),
                               -exact(a['hypothetical_envelope_gain_exact']),
                               a['affected_paths'],a['facet_index'],a['reassignment_cells']))
    return choices


def verify_receipt(cert,w16,w18_replay):
    members(cert,CERT_FIELDS)
    require(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['note']==NOTE,
            'W19 version or note changed')
    members(cert['scope_guards'],set(GUARDS))
    for k,v in GUARDS.items():require(type(cert['scope_guards'][k]) is bool and cert['scope_guards'][k] is v,
        'promoted unsupported theorem or proof gate')
    src=cert['source'];members(src,SOURCE_FIELDS)
    p=src['source_paths_prefix'];bits=src['local_grid_bits']
    require(type(p) is int and p in (40,677) and type(bits) is int and bits==(20 if p==677 else 12),
            'unsupported local precision or prefix')
    require(src['id']==('complete_677_proof_bottleneck_atlas' if p==677 else 'budget_40_proof_bottleneck_atlas')
        and src['parent_w18_replay_sha256']==P18 and src['parent_w18_commit']==C18
        and src['parent_w15_replay_sha256']==P15 and src['parent_w16_replay_sha256']==P16
        and type(src['max_actions_reported']) is int and src['max_actions_reported']==12
        and src['adaptive_policy']=='EXACT_LOCAL_GRID_QUADRATICS_THEN_HYPOTHETICAL_REASSIGNMENT',
        'W19 source policy changed')
    require(digest(src)==cert['source_sha256'],'W19 source fingerprint invalid')
    mapping=src['w15_original_angle_map_hex']
    require(type(mapping) is str and len(mapping)==1354 and all(x in '0123456789abcdef' for x in mapping),
            'W15 angle map not canonical hex')
    original=bytes.fromhex(mapping)
    require(sha256(original).hexdigest()==MAP_SHA and len(original)==677
            and set(original)==set(IDS),'W15 source angle mapping changed')
    require(digest(w18_replay)==P18 and digest(w16)==P16,
            'original W18 or W16 reference absent/modified')
    parent=cert['parent_w18_certificate']
    require(digest(parent)==PARENT_MAIN[p] and cert['parent_w18_main_sha256']==PARENT_MAIN[p]
        and cert['parent_w18_replay_sha256']==P18,'W18 parent main not fixed')
    require(w18_replay['profiles'][0 if p==677 else 1]['certificate']==parent,
            'W18 original parent profile mismatch')
    result=p18.verify(parent,w16)
    require(result.accepted,'independent original W18 parent rejection')
    require(cert['claim']==('CONDITIONAL_W19_COMPLETE_PROOF_BOTTLENECK_ATLAS' if p==677
                           else 'CONDITIONAL_W19_BUDGETED_PROOF_BOTTLENECK_ATLAS'),
            'W19 mathematical claim changed')
    require(type(cert['examined_paths']) is int and cert['examined_paths']==p
        and cert['dictionary_exhausted'] is (p==677)
        and type(cert['source_dictionary_total']) is int and cert['source_dictionary_total']==1089
        and type(cert['source_exclusions']) is int and cert['source_exclusions']==412
        and type(cert['original_full_retained']) is int and cert['original_full_retained']==677,
        'W19 quantifier/exhaustion forged')
    require(cert['new_container_polygon']==parent['new_polygon'] and
            cert['new_container_area_exact']==parent['new_area_exact'],
            'W19 may not assert a new area')
    indices=w16['profiles'][0]['certificate']['retained_indices']
    require(type(indices) is list and len(indices)==677 and len(set(indices))==677,
            'W16 provenance missing')
    usage={str(j):sum(int(k==j) for k in original[:p]) for j in IDS}
    require(cert['angle_usage']==usage and sum(usage.values())==p,
            'W15 pinned selected cells counts wrong')
    parent_rows=parent['facet_bounds'];normals=parent['parent_w17_certificate']['facet_normals']
    require(type(cert['facet_grid_bounds']) is list and len(cert['facet_grid_bounds'])==8,
            'missing facet grid rows')
    facet_savings={}
    for i,(row,source_row,n_raw) in enumerate(zip(cert['facet_grid_bounds'],parent_rows,normals)):
        members(row,FACET_FIELDS)
        n=tuple(exact(z) for z in n_raw)
        require(type(row['facet_index']) is int and row['facet_index']==i and
                row['normal_exact']==[str(x) for x in n] and
                row['uniform_bound_exact']==source_row['angle_l1_upper_exact'],
                'facet source mismatch')
        global_n=source_row['grid_numerator'];global_k=Q(global_n,1<<bits)
        require(type(row['cells']) is list and len(row['cells'])==4,'partial angle cells')
        local={}
        for j,cell_row in zip(IDS,row['cells']):
            members(cell_row,CELL_FIELDS)
            k=cell_row['local_numerator']
            require(type(cell_row['cell_index']) is int and cell_row['cell_index']==j
                and type(k) is int and 0<k<=global_n
                and cell_row['local_bound_exact']==str(Q(k,1<<bits)),
                'noncanonical local grid bound')
            for sx,sy in product((-1,1),repeat=2):
                require(polynomial_gap(n,Q(k,1<<bits),next(c for c in CELLS if c[0]==j),sx,sy)[0]>=0,
                        'incorrect all-parameter local positivity')
            witness=cell_row['previous_grid_counterexample'];members(witness,COUNTER_FIELDS)
            sx,sy=witness['sign_x'],witness['sign_y']
            require(type(sx) is int and sx in (-1,1) and type(sy) is int and sy in (-1,1),
                    'bad sign witness')
            t=exact(witness['parameter_exact']);_,center,radius=next(c for c in CELLS if c[0]==j)
            require(center-radius<=t<=center+radius,'grid lower bound witness outside cell')
            negative=signed_value(n,Q(k-1,1<<bits),t,sx,sy)
            require(negative<0 and str(negative)==witness['negative_gap_exact'],
                    'fake previous-grid failure witness')
            local[j]=Q(k,1<<bits)
        require(max(local.values())==global_k,'cell global max differs from W18 uniform')
        binding=[j for j in IDS if local[j]==global_k]
        gains=[str((global_k-local[j])/8) for j in IDS]
        require(row['binding_cells']==binding and row['cell_savings_exact']==gains,
                'incorrect binding classification or local envelope savings')
        facet_savings[i]={j:(global_k-local[j])/8 for j in IDS}
    items=cert['path_atlas']
    require(type(items) is list and len(items)==p,'path atlas count or prefix invalid')
    total=Q(0)
    for rank,row in enumerate(items):
        members(row,PATH_FIELDS)
        j=int(original[rank]);m=0;v=Q(0)
        for facet in range(8):
            saving=facet_savings[facet][j]
            v+=saving
            if saving>0:m|=1<<facet
        require(type(row['path_index']) is int and row['path_index']==indices[rank]
            and type(row['angle_cell_index']) is int and row['angle_cell_index']==j
            and type(row['facet_potential_mask']) is int and row['facet_potential_mask']==m
            and row['sum_individual_envelope_savings_exact']==str(v),
            'path/facet/source mapping or hypothetical saving forged')
        total+=v
    require(cert['total_pathwise_envelope_overhang_exact']==str(total),
            'path envelope overhang aggregate changed')
    all_actions=rank_schedule(cert['facet_grid_bounds'],usage)
    require(type(cert['positive_actions_considered']) is int and
            cert['positive_actions_considered']==len(all_actions)
        and cert['reported_actions']==all_actions[:12],
        'incorrect/adversarial action scheduling')
    cost=cert['cost_proxy'];members(cost,COST_FIELDS)
    require(cost=={'local_cell_quadratic_obligations':128,
                   'path_facet_lookups':8*p,
                   'hypothetical_actions_compared':len(all_actions),
                   'claimed_cpu_time_or_speedup':False},
            'proxy cost not independently reproducible')
    return {'source_paths':p,'fully_exhausted_selected_source':p==677,
            'facet_cell_checks':128,'exact_path_facet_lookups':8*p,
            'hypothetical_plans':len(all_actions),'top_plan':all_actions[0] if all_actions else None,
            'independent_original_w18_source_checked':True,
            'original_w15_selection_proven_by_this_receipt':False,
            'new_area_proved':False}


def verify(cert,w16,w18_replay):
    try:
        result=verify_receipt(cert,w16,w18_replay)
        return Verdict(True,'ACCEPTED_CONDITIONAL_PROOF_BOTTLENECK_ATLAS',str(result))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ArithmeticError,
            ZeroDivisionError,RecursionError) as e:
        return Verdict(False,'REJECTED',f'{type(e).__name__}: {str(e)[:200]}')
