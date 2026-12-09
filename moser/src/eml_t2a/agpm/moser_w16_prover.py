"""UNTRUSTED W16 receipt producer. The W16 checker never imports it."""
from __future__ import annotations
import hashlib,json
from . import moser_w16_core as c


def canonical(o):
    return (json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')


def issue(source):
    required={'id','parent_w15_commit','parent_w15_replay_sha256','mesh_intervals',
              'grid_step','closed_rounding_halfwidth','rational_lift_grid',
              'arclength_step','max_retained_paths','source_semantics'}
    if type(source) is not dict or set(source)!=required:raise ValueError('noncanonical W16 source')
    budget=source['max_retained_paths']
    name='complete_closed_sample_fibers' if budget==677 else 'budget_40_closed_sample_fibers'
    if (type(budget) is not int or budget not in (40,677) or source['id']!=name or
        source['parent_w15_commit']!=c.PARENT_COMMIT or
        source['parent_w15_replay_sha256']!=c.PARENT_SHA or
        type(source['mesh_intervals']) is not int or source['mesh_intervals']!=2 or
        source['grid_step']!='1/4' or
        source['closed_rounding_halfwidth']!='1/8' or
        source['rational_lift_grid']!='1/128' or
        source['arclength_step']!='1/2' or
        source['source_semantics']!='SET_VALUED_NEAREST_ROUNDING_CLOSED_SQUARES'):
        raise ValueError('source outside pinned W16 contract')
    r=c.build(budget)
    return {'schema':c.SCHEMA,'scope':c.SCOPE,'source':source,
            'source_sha256':hashlib.sha256(canonical(source)).hexdigest(),
            'parent_w15_replay_sha256':c.PARENT_SHA,'parent_w15_commit':c.PARENT_COMMIT,
            'finite_dictionary_total':1089,'w14_pairwise_excluded_indices':r['pair_rejected'],
            'w15_dual_excluded_indices':r['dual_rejected'],
            'retained_indices':r['kept'], 'exclusions_total':412,
            'closed_liftable_total':677,'examined_closed_liftable':budget,
            'all_closed_liftable_witnesses_checked':budget==677,
            'source_classification_complete':budget==677,
            'witnesses':r['witnesses'],
            'closed_square_boundary_witness_count':r['boundary_witnesses'],
            'inherited_w15_area_exact':c.OLD_AREA,
            'new_area_improvement_exact':'0',
            'outcome':('CERTIFIED_CLOSED_QUANTIZATION_SOURCE_CLASSIFICATION' if budget==677
                       else 'CERTIFIED_BUDGETED_CLOSED_SAMPLE_LIFTS'),
            'scope_guards':{'m15_m22_native_executed':False,
                            'w15_parent_replayed_by_receipt_itself':False,
                            'deterministic_tie_break_certified':False,
                            'all_original_curves_directly_enumerated':False,
                            'lean_machine_checked':False,
                            'new_moser_area_bound':False,
                            'moser_optimum_proved':False},
            'note':c.NOTE}
