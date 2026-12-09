"""UNTRUSTED W15 receipt producer, requires W14 complete parent record."""
from __future__ import annotations
from fractions import Fraction as Q
from . import moser_w15_core as c,moser_w14_checker as w14,moser_w10_core as w10,moser_w13_core as w13

EXPECTED={'id','parent_w14_replay_sha256','parent_w14_main_sha256',
          'parent_w14_commit','mesh_intervals','grid_step','rounding',
          'joint_dual_weight_01','joint_dual_weight_12','old_step',
          'new_step','denominator','max_retained_paths','angle_policy',
          'motion_policy','source_class'}

def source_check(s):
    if type(s) is not dict or set(s)!=EXPECTED:raise ValueError('noncanonical W15 source')
    budget=s['max_retained_paths']
    if type(budget) is not int or budget not in (40,677):raise ValueError('budget')
    if (s['id']!=('complete_joint_sample_dual' if budget==677 else 'budget_40_joint_prefix') or
        s['parent_w14_replay_sha256']!=c.PARENT_REPLAY_SHA or
        s['parent_w14_main_sha256']!=c.PARENT_MAIN_SHA or
        s['parent_w14_commit']!=c.PARENT_COMMIT or
        s['mesh_intervals']!=2 or s['grid_step']!='1/4' or
        s['rounding']!='CLOSED_NEAREST_COORDINATE_Q_OVER_2' or
        s['joint_dual_weight_01']!='1/4' or s['joint_dual_weight_12']!='1' or
        type(s['old_step']) is not int or s['old_step']!=2048 or
        type(s['new_step']) is not int or s['new_step']!=2190 or
        type(s['denominator']) is not int or s['denominator']!=65536 or
        s['angle_policy']!='REUSE_W14_VERIFIED_PATH_ANGLES' or
        s['motion_policy']!='FOUR_SEGMENTS_FIRST_16_RETAINED_ELSE_TWO' or
        s['source_class']!='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ'):
        raise ValueError('W15 source semantics mismatch')
    return budget

def issue(source,parent):
    budget=source_check(source)
    if (w14.sha(parent)!=c.PARENT_MAIN_SHA or
        parent['outcome']!='CERTIFIED_W14_EXACT_PRUNED_SE2_FINITE_NET' or
        parent['examined_retained_paths']!=725):
        raise ValueError('W14 pinned full parent mismatch')
    r=c.solve(parent,budget)
    return {'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
            'source':source,'source_sha256':w14.sha(source),
            'parent_w14_replay_sha256':c.PARENT_REPLAY_SHA,
            'parent_w14_main_sha256':c.PARENT_MAIN_SHA,
            'finite_dictionary_total':1089,'w14_pairwise_excluded_count':364,
            'w15_joint_additional_excluded_count':48,'cumulative_excluded_count':412,
            'not_excluded_count':677,'joint_dual_threshold_exact':'5/16',
            'newly_excluded_paths':r['new_exclusions'],
            'retained_indices':r['retained_indices'],
            'examined_retained_paths':budget,'retained_dictionary_exhausted':budget==677,
            'facet_normals':[[str(x),str(y)] for x,y in w10.NORMALS],
            'facet_rhs':[str(h) for h in r['facet_rhs']],
            'polygon':[[str(x),str(y)] for x,y in r['polygon']],
            'prior_area_exact':str(r['old_area']),
            'area_exact':str(r['area']),
            'area_improvement_exact':str(r['old_area']-r['area']),
            'angle_cells':[[str(t),str(h),hand] for t,h,hand in w13.cells()],
            'placements':r['placements'],'angle_use_counts':r['angle_counts'],
            'four_segment_placements':r['multi'],'nonconstant_placements':r['dynamic'],
            'bernstein_subdivision_depth':2,'orientation_group':'SE2',
            'outcome':('CERTIFIED_W15_JOINT_NECESSITY_AND_SE2_FINITE_NET' if budget==677 else 'CERTIFIED_W15_JOINT_BUDGETED_PREFIX'),
            'se2_cover_subject_to_w3_bridge':budget==677,
            'all_retained_paths_certified':budget==677,
            'all_kept_paths_proven_liftable':False,
            'native_m15_m21_checked':False,'lean_machine_checked':False,
            'all_angle_catalogs_exhausted':False,'general_moser_optimum_proved':False,
            'competitive_new_moser_bound_proved':False,
            'note':c.NOTE}
