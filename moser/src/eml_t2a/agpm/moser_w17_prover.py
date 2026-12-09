"""W17 untrusted deterministic exact-rational receipt producer."""
from __future__ import annotations
from . import moser_w17_core as c
from .moser_w16_checker import canonical,digest


def produce(source,w16_reference):
    if type(source) is not dict or set(source)!={'id','parent_w15_receipt_sha256',
            'parent_w16_receipt_sha256','parent_w16_commit','norm_grid_bits',
            'mesh_intervals','grid_step','rounding_halfwidth','parent_error_policy',
            'new_error_policy','max_liftable_paths','orientation_group'}:
        raise ValueError('unrecognized W17 source')
    budget=source['max_liftable_paths'];bits=source['norm_grid_bits']
    if (type(budget) is not int or budget not in (40,677) or
        type(bits) is not int or bits not in (4,12) or
        source['id']!=('complete_directional_mesh_tubes' if budget==677
                       else 'budget_40_directional_prefix') or
        (bits==12)!=(budget==677) or
        source['parent_w15_receipt_sha256']!=c.PARENT_W15_SHA or
        source['parent_w16_receipt_sha256']!=c.PARENT_W16_SHA or
        source['parent_w16_commit']!=c.PARENT_W16_COMMIT or
        source['mesh_intervals']!=2 or source['grid_step']!='1/4' or
        source['rounding_halfwidth']!='1/8' or
        source['parent_error_policy']!='HALF_L1_ALL_FACETS' or
        source['new_error_policy']!='ROTATION_SAFE_QUARTER_PLUS_SQRT2_EIGHTH_L2' or
        source['orientation_group']!='SE2'):
        raise ValueError('W17 fixed source semantics changed')
    if digest(w16_reference)!=c.PARENT_W16_SHA:
        raise ValueError('unpinned W16 receipt')
    full=w16_reference['profiles'][0]['certificate']
    kept=full['retained_indices']
    if len(kept)!=677 or not full['source_classification_complete']:
        raise ValueError('W16 source classification is not complete')
    a=c.derive(bits)
    return {
        'schema':c.SCHEMA,'scope':c.SCOPE,'source':source,
        'source_sha256':digest(source),'parent_w15_receipt_sha256':c.PARENT_W15_SHA,
        'parent_w16_receipt_sha256':c.PARENT_W16_SHA,
        'parent_w15_commit':c.PARENT_W15_COMMIT,
        'parent_w16_commit':c.PARENT_W16_COMMIT,
        'finite_dictionary_paths':1089,'excluded_by_w14':364,'excluded_by_w15':48,
        'w16_closed_liftable_paths':677,'transferred_paths_count':budget,
        'transferred_path_indices':kept[:budget],
        'facet_normals':[[str(x),str(y)] for x,y in a['normals']],
        'original_rhs_exact':list(map(str,a['old_rhs'])),
        'rational_norm_bounds':a['facet_bounds'],
        'sqrt2_scale':a['rho_scale'],'sqrt2_integer_upper':a['rho_integer_upper'],
        'sqrt2_upper_exact':a['rho_exact'],
        'new_rhs_exact':list(map(str,a['new_rhs'])),
        'old_polygon':[[str(x),str(y)] for x,y in a['old_polygon']],
        'new_polygon':[[str(x),str(y)] for x,y in a['new_polygon']],
        'old_area_exact':str(a['old_area']),'new_area_exact':str(a['new_area']),
        'area_improvement_exact':str(a['old_area']-a['new_area']),
        'claimed_continuum_curve_class':'NORMALIZED_UNIT_ARCLENGTH_1_LIPSCHITZ',
        'inherited_motion_policy':'REUSE_W15_WITNESSES_WITHOUT_RESEARCH',
        'outcome':('CONDITIONAL_W17_FULL_DIRECTIONAL_ERROR_TRANSFER' if budget==677
                   else 'CONDITIONAL_W17_BUDGETED_SOURCE_PREFIX'),
        'scope_guards':{
            'w15_parent_replayed_by_this_certificate':False,
            'w16_rounded_path_classification_rebuilt':True,
            'global_moser_optimum_proved':False,
            'competitive_new_moser_bound_proved':False,
            'lean_coq_checked':False,
            'native_m15_m24_checker_invoked':False,
            'all_angle_positions_exhausted':False,
            'deterministic_rounding_tiebreak_proved':False},
        'note':c.NOTE}
