"""Untrusted W11 candidate generator. All claims need independent W11 checker."""
from __future__ import annotations
from fractions import Fraction as Q
from . import moser_w11_core as c
from . import moser_w10_core as w


def issue(src):
    if (type(src) is not dict or set(src)!=set((
            'id','parent_w10_replay_sha256','angle_grid_denominator',
            'added_angle_radius_exact','uniform_erosion_denominator',
            'uniform_erosion_steps','max_paths','probe_next_erosion','search_policy'))):
        raise ValueError('W11 source missing/extra fields')
    if (src['parent_w10_replay_sha256']!=c.PARENT_SHA or
        type(src['angle_grid_denominator']) is not int or src['angle_grid_denominator']!=8 or
        src['added_angle_radius_exact']!='1/16384' or
        type(src['uniform_erosion_denominator']) is not int or src['uniform_erosion_denominator']!=65536 or
        type(src['uniform_erosion_steps']) is not int or src['uniform_erosion_steps']!=87 or
        type(src['max_paths']) is not int or not 1<=src['max_paths']<=1089 or
        type(src['probe_next_erosion']) is not bool or src['probe_next_erosion']!=(src['max_paths']==1089) or
        src['search_policy']!='FIRST_CERTIFIED_ENVELOPE_THEN_EXACT_QUADRATIC_REPLAY'):
        raise ValueError('bad W11 source scope')
    oldpoly,oldarea=w.polygon(c.PREVIOUS_STEP)
    result=c.solve(c.STEP,src['max_paths'],src['probe_next_erosion'])
    if result['next_gap'] is None and src['max_paths']==1089:
        raise ValueError('missing reported next bounded envelope gap')
    newpoly,area=result['polygon'],result['area']
    if not area<oldarea:raise ValueError('no strict area reduction')
    state='CERTIFIED_W11_EXTENDED_SE2_QUADRATIC_FINITE_NET' if src['max_paths']==1089 else 'CERTIFIED_W11_QUADRATIC_BUDGETED_PREFIX'
    return {
        'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
        'source':src,'source_sha256':c.digest(src),
        'parent_w10_replay_sha256':c.PARENT_SHA,
        'inherited_cayley_count':32,'new_cayley_count':29,
        'angle_cells':[[str(t),str(r),e] for t,r,e in c.intervals()],
        'facet_normals_exact':[[str(x),str(y)] for x,y in w.NORMALS],
        'new_support_rhs_exact':[str(z-Q(c.STEP,65536)) for z in w.SUPPORTS],
        'baseline_area_exact':str(oldarea),'new_area_exact':str(area),
        'area_reduction_exact':str(oldarea-area),
        'dictionary_total_paths':1089,'examined_paths':src['max_paths'],
        'dictionary_exhausted':src['max_paths']==1089,
        'placements':result['placements'],'new_angle_usage':sum(result['usage'][32:]),
        'angle_usage_counts':result['usage'],
        'global_envelope_min_slack_exact':str(result['minimum_slack']),
        'next_erosion_envelope_probe':({
            'next_inward_steps':88,
            'first_envelope_catalog_gap_path_index':result['next_gap'],
            'inspected_angle_cells':61,
            'meaning':'ONLY_RATIONAL_OUTER_ENVELOPE_CATALOG_GAP_NOT_GEOMETRIC_IMPOSSIBILITY',
        } if src['max_paths']==1089 else None),
        'whole_interval_exact_quadratic_checked':True,
        'orientation_group':'SE2','outcome':state,
        'm15_native_checker_invoked':False,'lean_machine_checked':False,
        'complete_angle_search_proved':False,'global_moser_optimum_proved':False,
        'competitive_new_moser_bound_proved':False,'note':c.NOTE}
