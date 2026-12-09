"""W10 untrusted proof producer; check with moser_w10_checker.verify."""
from __future__ import annotations
from . import moser_w10_core as c


def issue(source):
    if (type(source) is not dict or set(source)!={
            'id','parent_w9_replay_sha256','angle_subdivision_factor',
            'uniform_support_erosion_denominator','uniform_support_erosion_steps',
            'max_paths','probe_next_grid_step','search_policy'}):
        raise ValueError('noncanonical W10 source')
    if (source['parent_w9_replay_sha256']!=c.PARENT_SHA or
            type(source['angle_subdivision_factor']) is not int or
            source['angle_subdivision_factor']!=8 or
            type(source['uniform_support_erosion_denominator']) is not int or
            source['uniform_support_erosion_denominator']!=65536 or
            type(source['uniform_support_erosion_steps']) is not int or
            source['uniform_support_erosion_steps']!=57 or
            type(source['max_paths']) is not int or not 1<=source['max_paths']<=1089 or
            type(source['probe_next_grid_step']) is not bool or
            source['probe_next_grid_step']!=(source['max_paths']==1089) or
            source['search_policy']!='EXACT_EIGHT_WAY_CAYLEY_REFINEMENT_FIRST_FEASIBLE_RATIONAL_TRANSLATION'):
        raise ValueError('unexpected W10 source or parent')
    pts0,area0=c.polygon(0)
    result=c.solve(source['uniform_support_erosion_steps'],source['max_paths'],
                   source['probe_next_grid_step'])
    pts,area=result['polygon'],result['area']
    assert area0==c.OLD_AREA and area<area0
    full=source['max_paths']==1089
    if full and result['next_gap'] is None:
        raise ValueError('advertised next-step fixed-catalog gap not found')
    probe=({'inward_steps':58,'first_catalog_gap_path_index':result['next_gap'],
            'angle_subcells_examined':32,
            'meaning':'FINITE_32_SUBCELL_CATALOG_INSUFFICIENT_NOT_SE2_IMPOSSIBILITY'}
           if full else None)
    return {
        'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
        'source':source,'source_sha256':c.digest(source),
        'parent_w9_replay_sha256':c.PARENT_SHA,
        'inherited_angular_cells':[[str(t),str(c.ANGLE_RADIUS),1] for t in c.ANGLE_CENTERS],
        'refined_angular_cells':[[str(t),str(r),hand] for t,r,hand in c.subcells()],
        'angle_subcell_catalog_exhausted':True,
        'baseline_polygon':[[str(x),str(y)] for x,y in pts0],
        'new_polygon':[[str(x),str(y)] for x,y in pts],
        'facet_normals_exact':[[str(x),str(y)] for x,y in c.NORMALS],
        'new_facet_support_rhs_exact':[str(x-c.F(57,65536)) for x in c.SUPPORTS],
        'old_area_exact':str(area0),'new_area_exact':str(area),
        'area_reduction_exact':str(area0-area),
        'area_reduction_fraction_exact':str((area0-area)/area0),
        'dictionary_total_paths':1089,'examined_paths':source['max_paths'],
        'dictionary_exhausted':full,
        'placements':result['placements'],'subcell_usage_counts':result['counts'],
        'global_min_slack_exact':str(result['minimum_slack']),
        'next_erosion_probe':probe,
        'outcome':('CERTIFIED_REFINED_SE2_FINITE_NET_GRID_THRESHOLD' if full
                   else 'CERTIFIED_BUDGETED_REFINED_SE2_PREFIX'),
        'orientation_group':'SE2',
        'fixed_catalog_uniform_grid_threshold_only':True,
        'global_moser_optimum_proved':False,
        'competitive_new_moser_bound_proved':False,
        'all_rotation_angles_exhausted':False,
        'lean_machine_checked':False,
        'note':c.NOTE,
    }
