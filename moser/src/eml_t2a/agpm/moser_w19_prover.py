"""Untrusted W19 receipt writer. Only the independent W19 checker accepts proofs."""
from __future__ import annotations
from . import moser_w19_core as core
from .moser_w16_checker import digest


def produce(source,parent_w18,w16_replay):
    budget=source.get('source_paths_prefix')
    if budget not in (40,677) or type(budget) is not int:
        raise ValueError('unsupported budget')
    v16=w16_replay['profiles'][0]['certificate']
    indices=v16['retained_indices']
    result=core.build_atlas(parent_w18,source,indices)
    return {'schema':core.SCHEMA,'scope':core.SCOPE,'source':source,
        'source_sha256':digest(source),
        'parent_w18_replay_sha256':core.P18,
        'parent_w18_main_sha256':digest(parent_w18),
        'parent_w18_certificate':parent_w18,
        'source_dictionary_total':1089,'source_exclusions':412,
        'original_full_retained':677,'examined_paths':budget,
        'dictionary_exhausted':budget==677,
        'angle_usage':result['angle_usage'],
        'facet_grid_bounds':result['facet_grid_bounds'],
        'path_atlas':result['path_atlas'],
        'total_pathwise_envelope_overhang_exact':result['total_pathwise_envelope_overhang_exact'],
        'positive_actions_considered':result['positive_actions_considered'],
        'reported_actions':result['reported_actions'],
        'cost_proxy':result['cost_proxy'],
        'claim':('CONDITIONAL_W19_COMPLETE_PROOF_BOTTLENECK_ATLAS' if budget==677
                 else 'CONDITIONAL_W19_BUDGETED_PROOF_BOTTLENECK_ATLAS'),
        'new_container_polygon':parent_w18['new_polygon'],
        'new_container_area_exact':parent_w18['new_area_exact'],
        'scope_guards':core.GUARDS.copy(),
        'note':core.NOTE}
