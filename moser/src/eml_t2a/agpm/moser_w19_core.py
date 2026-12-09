"""W19 untrusted producer-side proof-bottleneck atlas.

All claims concern exact rational envelope conservatism. Candidate plans do
NOT prove alternate motions exist or that a shared polygon can be tightened.
"""
from __future__ import annotations
from fractions import Fraction as F
from itertools import combinations, product
from hashlib import sha256
from . import moser_w18_core as p18

SCHEMA='agpm-moser-w19-bottleneck-atlas-v1'
SCOPE='CONDITIONAL_W15_SELECTION_W18_ENVELOPE_ADVISORY_ONLY'
P18='17b860511a18ae45370631fa04d7f45adb00b7cb43056ea28f6aa0883f65c62d'
C18='90aced9c71914817b7351371acfb03312d590c5c'
P15=p18.PARENT_W15_REPLAY_SHA
P16=p18.PARENT_W16_REPLAY_SHA
ASSIGNMENT_SHA='492ae6765fd84a87b58c6111fc94c7510878a8046fae2d67054c7c7e7b4f30da'
IDS=(0,8,16,24)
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


def canonical_assignment(s):
    if type(s) is not str or len(s)!=1354 or any(ch not in '0123456789abcdef' for ch in s):
        raise ValueError('expected fixed 677-byte lowercase hex W15 original map')
    raw=bytes.fromhex(s)
    if sha256(raw).hexdigest()!=ASSIGNMENT_SHA or set(raw)!={0,8,16,24}:
        raise ValueError('unrecognized original W15 angle map')
    return tuple(raw)


def min_quadratic(n,k,idx,sx,sy):
    cell=next((x for x in p18.ANGLE_CELLS if x[0]==idx),None)
    if cell is None:raise ValueError('unrecognized cell')
    _,t,h,hand=cell
    if hand!=1:raise ValueError('SE2 only')
    nx,ny=n
    a=k+sx*nx+sy*ny
    b=2*(sy*nx-sx*ny)
    c=k-sx*nx-sy*ny
    return p18.quadratic_min(a,b,c,t-h,t+h)


def local_bound(n,idx,bits,global_numerator):
    scale=1<<bits
    def all_valid(m):
        return all(min_quadratic(n,F(m,scale),idx,sx,sy)[0]>=0
                   for sx,sy in product((-1,1),repeat=2))
    if not all_valid(global_numerator):raise ValueError('parent global K invalid for cell')
    lo,hi=0,global_numerator
    while lo<hi:
        k=(lo+hi)//2
        if all_valid(k):hi=k
        else:lo=k+1
    result=lo
    if result<1:raise ValueError('unexpected zero local bound')
    for sx,sy in product((-1,1),repeat=2):
        gap,t=min_quadratic(n,F(result-1,scale),idx,sx,sy)
        if gap<0:
            return {'cell_index':idx,'local_numerator':result,'local_bound_exact':str(F(result,scale)),
                    'previous_grid_counterexample':{'sign_x':sx,'sign_y':sy,
                         'parameter_exact':str(t),'negative_gap_exact':str(gap)}}
    raise ValueError('missing lower-grid counterexample')


def action_schedule(facets,usage,max_output):
    active=tuple(i for i in IDS if usage[str(i)]>0)
    actions=[]
    for f,facet in enumerate(facets):
        local={row['cell_index']:F(row['local_bound_exact']) for row in facet['cells']}
        old=F(facet['uniform_bound_exact'])
        for count in (1,2):
            for remove in combinations(active,count):
                remains=[local[i] for i in active if i not in remove]
                if not remains:continue
                next_bound=max(remains)
                gain=(old-next_bound)/8
                if gain<=0:continue
                affected=sum(usage[str(i)] for i in remove)
                actions.append({'facet_index':f,'reassignment_cells':list(remove),
                    'affected_paths':affected,'hypothetical_envelope_gain_exact':str(gain),
                    'gain_per_affected_path_exact':str(gain/affected),
                    'target_policy':'SEARCH_ALTERNATE_SE2_CERTIFIED_PLACEMENTS_FIRST'})
    actions.sort(key=lambda r:(-F(r['gain_per_affected_path_exact']),
                               -F(r['hypothetical_envelope_gain_exact']),
                               r['affected_paths'],r['facet_index'],r['reassignment_cells']))
    return actions[:max_output],len(actions)


def build_atlas(parent,source,indices):
    if type(source) is not dict or set(source)!={'id','parent_w18_replay_sha256',
        'parent_w18_commit','parent_w15_replay_sha256','parent_w16_replay_sha256',
        'source_paths_prefix','local_grid_bits','w15_original_angle_map_hex',
        'max_actions_reported','adaptive_policy'}:
        raise ValueError('noncanonical W19 source')
    budget=source['source_paths_prefix']
    if budget not in (40,677) or type(budget) is not int or source['local_grid_bits']!=(20 if budget==677 else 12):
        raise ValueError('invalid W19 prefix or precision')
    if (source['id']!=('complete_677_proof_bottleneck_atlas' if budget==677 else 'budget_40_proof_bottleneck_atlas')
        or source['parent_w18_replay_sha256']!=P18 or source['parent_w18_commit']!=C18
        or source['parent_w15_replay_sha256']!=P15 or source['parent_w16_replay_sha256']!=P16
        or type(source['max_actions_reported']) is not int or source['max_actions_reported']!=12
        or source['adaptive_policy']!='EXACT_LOCAL_GRID_QUADRATICS_THEN_HYPOTHETICAL_REASSIGNMENT'):
        raise ValueError('W19 source mismatch')
    fullmap=canonical_assignment(source['w15_original_angle_map_hex'])
    if len(indices)!=677 or len(set(indices))!=677:
        raise ValueError('W16 full indices absent')
    map0=fullmap[:budget]
    parentrows=parent['facet_bounds']
    if len(parentrows)!=8:raise ValueError('not a W18 parent')
    normals=tuple(tuple(F(x) for x in xy) for xy in parent['parent_w17_certificate']['facet_normals'])
    bits=source['local_grid_bits']
    facets=[]
    for i,(n,row) in enumerate(zip(normals,parentrows)):
        glob=row['grid_numerator']
        row_cells=[local_bound(n,idx,bits,glob) for idx in IDS]
        if max(r['local_numerator'] for r in row_cells)!=glob:
            raise ValueError('local maxima not equal uniform W18 bound')
        savings=[(F(glob-r['local_numerator'],1<<bits)/8) for r in row_cells]
        facets.append({'facet_index':i,'normal_exact':list(map(str,n)),
            'uniform_bound_exact':row['angle_l1_upper_exact'],
            'cells':row_cells,
            'binding_cells':[r['cell_index'] for r in row_cells if r['local_numerator']==glob],
            'cell_savings_exact':list(map(str,savings))})
    usage={str(idx):map0.count(idx) for idx in IDS}
    entries=[];total=F(0)
    for rank,(path_index,cell) in enumerate(zip(indices,map0)):
        gain=F(0);mask=0
        for i,facet in enumerate(facets):
            lookup=next(r for r in facet['cells'] if r['cell_index']==cell)
            difference=(F(facet['uniform_bound_exact'])-F(lookup['local_bound_exact']))/8
            if difference>0:mask|=(1<<i)
            gain+=difference
        entries.append({'path_index':path_index,'angle_cell_index':cell,
                        'facet_potential_mask':mask,'sum_individual_envelope_savings_exact':str(gain)})
        total+=gain
    actions,action_count=action_schedule(facets,usage,source['max_actions_reported'])
    return {'facet_grid_bounds':facets,'path_atlas':entries,'angle_usage':usage,
        'reported_actions':actions,'positive_actions_considered':action_count,
        'total_pathwise_envelope_overhang_exact':str(total),
        'cost_proxy':{'local_cell_quadratic_obligations':8*4*4,
                      'path_facet_lookups':8*budget,
                      'hypothetical_actions_compared':action_count,
                      'claimed_cpu_time_or_speedup':False}}
