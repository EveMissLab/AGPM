"""W8 candidate producer. Outputs are UNTRUSTED until W8 checker accepts."""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w8_core as w8, moser_w0_core as w0
from . import moser_w7_checker as w7c
from . import moser_w5_prover as w5p, moser_w5_checker as w5c


def issue(source:dict, parent_main:dict)->dict:
    w8.parse_source(source)
    if w0.digest(parent_main)!=w8.PARENT_MAIN_SHA:raise ValueError('W7 parent certificate hash mismatch')
    verdict=w7c.verify(parent_main)
    if not verdict.accepted or parent_main['outcome']!='CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP':
        raise ValueError('W7 parent mathematical certificate rejected')
    data=w8.search(source,parent_main)
    area,polygon,center,residuals=data['final']
    if area>=data['initial_area'] or data['counts']==(0,)*8:
        raise ValueError('no certified strict-direction improvement')
    new_source={**parent_main['optimized_w5_certificate']['source'],
                'container_polygon':[[str(x),str(y)] for x,y in polygon]}
    child=w5p.issue(new_source)
    accepted=w5c.verify(child)
    if not accepted.accepted or not child['se2_cover_certified_subject_to_bridge']:
        raise ValueError('rotated-normal polygon failed full W5 validation')
    status=('CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP'
            if data['terminal']=='NO_CERTIFIED_IMPROVING_SIGNED_GRID_NEIGHBOR'
            else 'CERTIFIED_RATIONAL_NORMAL_TILT_BUDGETED_DESCENT')
    return {
        'schema':w8.SCHEMA,'scope':w8.SCOPE,'bridge':w8.BRIDGE,
        'source':source,'source_sha256':w0.digest(source),
        'parent_w7_main_certificate_sha256':w0.digest(parent_main),
        'parent_w7_main_certificate':parent_main,
        'original_normals_exact':[[str(x),str(y)] for x,y in w8.NORMALS],
        'fixed_support_rhs_exact':list(map(str,data['fixed_rhs'])),
        'certified_w6_slack_exact':list(map(str,data['slack'])),
        'w6_bounding_abs_exact':list(map(str,data['w6_bbox_abs'])),
        'search_trace':data['trace'],
        'chosen_signed_tilt_steps':list(data['counts']),
        'search_terminal_reason':data['terminal'],
        'tilted_normals_exact':[[str(x),str(y)] for x,y in w8.normals_of(data['counts'],source['tilt_denominator'])],
        'baseline_polygon':[[str(x),str(y)] for x,y in data['initial_polygon']],
        'new_container_polygon':[[str(x),str(y)] for x,y in polygon],
        'bbox_center_exact':list(map(str,center)),
        'exact_facet_residuals':list(map(str,residuals)),
        'base_area_exact':str(data['initial_area']),
        'new_area_exact':str(area),
        'area_reduction_exact':str(data['initial_area']-area),
        'area_reduction_fraction':str((data['initial_area']-area)/data['initial_area']),
        'optimized_w5_certificate':child,
        'outcome':status,
        'all_original_interval_placements_transportable':True,
        'w5_exhaustive_finite_dictionary_covered':True,
        'se2_cover_certified_subject_to_w3_bridge':True,
        'eight_facets_remain_active':True,
        'normals_no_longer_fixed':True,
        'global_moser_optimum_proved':False,
        'new_competitive_moser_bound_proved':False,
        'continuous_direction_local_optimum_proved':False,
        'lean_machine_checked':False,
        'note':w8.NOTE,
    }
