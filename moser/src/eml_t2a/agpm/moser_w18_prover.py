"""W18 UNTRUSTED receipt writer. Parent and W15 angle-subset proof are external."""
from __future__ import annotations
from . import moser_w18_core as c
from .moser_w16_checker import digest

GUARDS={'w15_parent_replayed_inside_receipt':False,
        'w15_angle_histogram_checked_by_windows_parent_gate':False,
        'w17_parent_verified_by_standalone_checker':True,
        'new_global_moser_optimum':False,
        'competitive_moser_world_record':False,
        'all_rotation_angles_exhausted':False,
        'lean_coq_checked':False,
        'native_agpm_m15_m25_run':False,
        'deterministic_rounding_tie_rule_resolved':False}


def produce(source,parent,reference_sha):
    if type(source) is not dict or set(source)!={'id','parent_w17_replay_sha256','parent_w17_commit',
           'parent_w15_replay_sha256','parent_w16_replay_sha256','max_source_paths',
           'upper_grid_bits','rotation_policy','angle_selection_policy','rounding_halfwidth'}:
        raise ValueError('W18 source schema mismatch')
    budget=source['max_source_paths'];bits=source['upper_grid_bits']
    if (type(budget) is not int or type(bits) is not int or
        (budget,bits) not in ((677,20),(40,12)) or
        source['id']!=('complete_four_cell_angular_error' if budget==677 else 'budget_40_angular_error') or
        source['parent_w17_replay_sha256']!=c.PARENT_W17_REPLAY_SHA or
        source['parent_w17_commit']!=c.PARENT_W17_COMMIT or
        source['parent_w15_replay_sha256']!=c.PARENT_W15_REPLAY_SHA or
        source['parent_w16_replay_sha256']!=c.PARENT_W16_REPLAY_SHA or
        source['rotation_policy']!='SE2_CAYLEY_CLOSED' or
        source['angle_selection_policy']!='W15_ORIGINAL_FOUR_SELECTED_CELLS_ONLY' or
        source['rounding_halfwidth']!='1/8'):
        raise ValueError('W18 fixed proof scope changed')
    if (reference_sha != c.PARENT_MAIN_SHA['complete_directional_mesh_tubes' if budget==677 else 'budget_40_directional_prefix']
        or digest(parent)!=reference_sha or parent.get('transferred_paths_count')!=budget):
        raise ValueError('W17 parent object/digest inconsistent')
    a=c.derive(parent,bits)
    out={'schema':c.SCHEMA,'scope':c.SCOPE,'source':source,'source_sha256':digest(source),
         'parent_w17_replay_sha256':c.PARENT_W17_REPLAY_SHA,
         'parent_w17_main_sha256':reference_sha,
         'parent_w15_replay_sha256':c.PARENT_W15_REPLAY_SHA,
         'parent_w16_replay_sha256':c.PARENT_W16_REPLAY_SHA,
         'parent_w17_certificate':parent,
         'angle_subset':[[i,str(t),str(h),hand] for i,t,h,hand in c.ANGLE_CELLS],
         'w15_original_full_usage':c.FULL_USAGE,'w15_original_prefix40_usage':c.PREFIX_USAGE,
         'source_paths_transferred':budget,'source_dictionary_total':1089,
         'source_paths_proven_excluded':412,'source_paths_unexcluded':677,
         'quadratic_upper_grid_bits':bits,'facet_bounds':a['facet_bounds'],
         'old_polygon':[[str(x),str(y)] for x,y in a['old_polygon']],
         'new_polygon':[[str(x),str(y)] for x,y in a['new_polygon']],
         'old_area_exact':str(a['old_area']),'new_area_exact':str(a['new_area']),
         'area_improvement_exact':str(a['old_area']-a['new_area']),
         'claim':('CONDITIONAL_W18_FULL_FOUR_CELL_SUPPORT_TRANSFER' if budget==677 else
                  'CONDITIONAL_W18_BUDGETED_FOUR_CELL_SUPPORT_TRANSFER'),
         'scope_guards':GUARDS.copy(),'note':c.NOTE}
    return out
