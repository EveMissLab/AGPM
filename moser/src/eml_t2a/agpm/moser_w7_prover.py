"""Untrusted W7 producer; independent W7 checker must accept its output."""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w7_core as w7, moser_w0_core as w0
from . import moser_w5_prover as w5p, moser_w5_checker as w5c


def issue(source: dict, baseline_w5_certificate: dict)->dict:
    w7.parse_source(source)
    if w0.digest(baseline_w5_certificate)!=w7.PARENT_CERT_SHA:
        raise ValueError('W7 requires exact W6 winning W5 parent receipt')
    chk=w5c.verify(baseline_w5_certificate)
    if not chk.accepted or not baseline_w5_certificate['se2_cover_certified_subject_to_bridge']:
        raise ValueError('W7 parent W5 certificate not accepted as exhaustive SE2')
    original,support,slack=w7.slack_ledger(baseline_w5_certificate)
    trace,steps,(area,polygon,shift),terminal,baseline_area=w7.search(source,support,slack)
    if not (F(0)<area<baseline_area) or len(set(steps))==1:
        raise ValueError('W7 did not obtain nonhomothetic strict improvement')
    new_w5_source={**baseline_w5_certificate['source'],
                   'container_polygon':[[str(x),str(y)] for x,y in polygon]}
    new_w5=w5p.issue(new_w5_source)
    accepted=w5c.verify(new_w5)
    if not accepted.accepted or not new_w5['se2_cover_certified_subject_to_bridge']:
        raise ValueError('W7 optimized shape fails independent W5 checker')
    return {
        'schema':w7.SCHEMA,'scope':w7.SCOPE,'bridge':w7.BRIDGE,
        'source':source,'source_sha256':w0.digest(source),
        'parent_w5_certificate_sha256':w0.digest(baseline_w5_certificate),
        'parent_w5_certificate':baseline_w5_certificate,
        'eight_facet_normals':[[str(x),str(y)] for x,y in w7.NORMALS],
        'baseline_support_exact':[str(x) for x in support],
        'certified_base_facet_slack_exact':[str(x) for x in slack],
        'search_trace':trace,'chosen_offset_steps':list(steps),
        'search_terminal_reason':terminal,
        'center_shift_exact':[str(x) for x in shift],
        'new_container_polygon':[[str(x),str(y)] for x,y in polygon],
        'base_area_exact':str(baseline_area),'new_area_exact':str(area),
        'area_reduction_exact':str(baseline_area-area),
        'area_reduction_fraction':str((baseline_area-area)/baseline_area),
        'optimized_w5_certificate':new_w5,
        'outcome':('CERTIFIED_EIGHT_FACET_GRID_LOCAL_STOP' if terminal=='NO_FEASIBLE_IMPROVING_UNIT_STEP'
                   else 'CERTIFIED_EIGHT_FACET_BUDGETED_DESCENT'),
        'all_original_interval_placements_transportable':True,
        'w5_exhaustive_finite_dictionary_covered':True,
        'se2_cover_certified_subject_to_w3_bridge':True,
        'all_eight_facet_normals_fixed':True,
        'global_moser_optimum_proved':False,
        'new_competitive_moser_bound_proved':False,
        'unrestricted_rotation_optimization_proved':False,
        'lean_machine_checked':False,'note':w7.NOTE,
    }
