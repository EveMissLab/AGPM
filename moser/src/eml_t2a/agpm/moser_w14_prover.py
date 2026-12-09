"""W14 untrusted finite-net certificate producer; checker never imports this."""
from __future__ import annotations
from . import moser_w14_core as c,moser_w10_core as w10,moser_w13_checker as w13checker
from fractions import Fraction as Q


def issue(source,parent_main):
    expected={'id','parent_w13_replay_sha256','parent_w13_main_sha256','parent_w13_commit',
              'mesh_intervals','grid_step','quantization_rule','pruning_rule',
              'parent_step','target_step','denominator','max_retained_paths',
              'angle_policy','motion_policy','source_class'}
    if type(source) is not dict or set(source)!=expected:raise ValueError('W14 source fields')
    budget=source['max_retained_paths']
    if (type(budget) is not int or budget not in (40,725)
        or source['id']!=('full_lipschitz_filtered_net' if budget==725 else 'budget_40_lipschitz_filtered_prefix')
        or source['parent_w13_replay_sha256']!=c.PARENT_REPLAY_SHA
        or source['parent_w13_main_sha256']!=c.PARENT_MAIN_SHA
        or source['parent_w13_commit']!=c.PARENT_COMMIT
        or type(source['mesh_intervals']) is not int or source['mesh_intervals']!=2
        or source['grid_step']!='1/4'
        or source['quantization_rule']!='CLOSED_NEAREST_COORDINATE_Q_OVER_2'
        or source['pruning_rule']!='PAIRWISE_SQUARED_BOX_DISTANCE_NECESSITY'
        or type(source['parent_step']) is not int or source['parent_step']!=136
        or type(source['target_step']) is not int or source['target_step']!=2048
        or type(source['denominator']) is not int or source['denominator']!=65536
        or source['angle_policy']!='PARENT_FIRST_THEN_65_CELLS'
        or source['motion_policy']!='FOUR_SEGMENTS_FIRST_16_RETAINED_ELSE_TWO'
        or source['source_class']!='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ'):
        raise ValueError('unsupported W14 source policy')
    if (w13checker.sha(parent_main)!=c.PARENT_MAIN_SHA
        or parent_main['outcome']!='CERTIFIED_W13_PIECEWISE_SE2_FINITE_NET'
        or parent_main['examined_paths']!=1089):
        raise ValueError('unrecognized W13 parent')
    out=c.compute(parent_main,budget)
    old=out['old_area'];new=out['area']
    return {'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
            'source':source,'source_sha256':w13checker.sha(source),
            'parent_w13_replay_sha256':c.PARENT_REPLAY_SHA,
            'parent_w13_main_sha256':c.PARENT_MAIN_SHA,
            'finite_dictionary_total':1089,'liftability_excluded_count':364,
            'not_excluded_by_liftability_count':725,'excluded_paths':out['pruned'],
            'retained_indices':out['kept'],
            'examined_retained_paths':budget,'retained_dictionary_exhausted':budget==725,
            'angle_cells':[[str(t),str(r),hand] for t,r,hand in c.w13.cells()],
            'facet_normals':[[str(x),str(y)] for x,y in w10.NORMALS],
            'facet_rhs':[str(x-Q(c.TARGET_STEP,c.DEN)) for x in w10.SUPPORTS],
            'polygon':[[str(x),str(y)] for x,y in out['polygon']],
            'prior_area_exact':str(old),'area_exact':str(new),
            'area_improvement_exact':str(old-new),
            'placements':out['placements'],'angle_use_counts':out['counts'],
            'four_segment_placements':out['multi'],
            'nonconstant_placements':out['dynamic'],
            'bernstein_subdivision_depth':2,'orientation_group':'SE2',
            'outcome':('CERTIFIED_W14_EXACT_PRUNED_SE2_FINITE_NET' if budget==725
                       else 'CERTIFIED_W14_FILTERED_BUDGETED_PREFIX'),
            'se2_cover_subject_to_w3_analytic_bridge':budget==725,
            'all_retained_paths_certified':budget==725,
            'all_angles_exhausted':False,'all_kept_paths_proven_liftable':False,
            'native_m15_m20_checked':False,'lean_machine_checked':False,
            'general_moser_optimum_proved':False,'competitive_new_moser_bound_proved':False,
            'note':c.NOTE}
