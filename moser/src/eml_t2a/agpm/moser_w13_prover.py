"""W13 receipt producer; W13 checker treats all data as untrusted."""
from __future__ import annotations
from fractions import Fraction as Q
from . import moser_w13_core as c, moser_w10_core as w10
import json,hashlib

def sha(obj):
    return hashlib.sha256((json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')).hexdigest()

PARENT_MAIN='07686d03a0e3d2e1aeab467e91bcbeb84a4c63d4b873372a4641fb7e42cace25'

def issue(src):
    keys={'id','parent_w12_replay_sha256','parent_w12_main_sha256',
          'parent_w12_commit','base_step','target_step','step_denominator',
          'added_angle_centers','added_angle_radius','knot_policy','max_paths',
          'search_policy'}
    if type(src) is not dict or set(src)!=keys:raise ValueError('source fields')
    n=src['max_paths']
    if (src['id'] not in ('complete_65_piecewise_translation','budget_40_piecewise_prefix')
        or type(n) is not int or n not in (40,1089)
        or (src['id']=='complete_65_piecewise_translation') != (n==1089)
        or src['parent_w12_replay_sha256']!=c.PARENT_SHA
        or src['parent_w12_main_sha256']!=PARENT_MAIN
        or src['parent_w12_commit']!=c.PARENT_COMMIT
        or type(src['base_step']) is not int or src['base_step']!=c.BASE_STEP
        or type(src['target_step']) is not int or src['target_step']!=c.STEP
        or type(src['step_denominator']) is not int or src['step_denominator']!=c.DEN
        or src['added_angle_centers']!=['-6165/8192','49291/65536']
        or src['added_angle_radius']!='1/1048576'
        or src['knot_policy']!='MIDPOINT_SHARED_CONTINUOUS_ONE_KNOT'
        or src['search_policy']!='FIRST_CERTIFIED_PIECEWISE_BERNSTEIN'):
        raise ValueError('unrecognized W13 source policy')
    info=c.solve(n)
    cells=c.cells();normals=w10.NORMALS
    rhs=tuple(x-Q(c.STEP,c.DEN) for x in w10.SUPPORTS)
    return {'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
            'source':src,'source_sha256':sha(src),
            'parent_w12_replay_sha256':c.PARENT_SHA,
            'parent_w12_main_sha256':PARENT_MAIN,
            'angle_cells':[[str(t),str(r),hand] for t,r,hand in cells],
            'old_area_exact':str(info['old_area']),
            'new_area_exact':str(info['area']),
            'area_reduction_exact':str(info['old_area']-info['area']),
            'polygon':[[str(x),str(y)] for x,y in info['polygon']],
            'facet_normals':[[str(x),str(y)] for x,y in normals],
            'facet_rhs':[str(x) for x in rhs],
            'finite_dictionary_total':1089,'examined_paths':n,
            'dictionary_exhausted':n==1089,
            'placements':info['placements'],
            'used_angle_counts':info['usage'],
            'new_angle_placements':info['new_count'],
            'nonconstant_piecewise_placements':info['dynamic'],
            'bernstein_depth':2,'orientation_group':'SE2',
            'outcome':('CERTIFIED_W13_PIECEWISE_SE2_FINITE_NET' if n==1089 else
                       'CERTIFIED_W13_BUDGETED_PREFIX'),
            'all_angles_exhausted':False,
            'native_m15_m18_checker_invoked':False,
            'lean_machine_checked':False,
            'global_moser_optimum_proved':False,
            'competitive_new_bound_proved':False,
            'note':c.NOTE}
