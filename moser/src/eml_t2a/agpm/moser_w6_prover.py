"""Untrusted W6 exact dyadic scale-search proof receipt issuer."""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0
from . import moser_w6_core as w6
from . import moser_w5_prover as w5p


def issue(source):
    result=w6.search(source)
    lo=result['final_lower'];hi=result['final_upper']
    best=w6.scale_polygon(result['source_polygon'],hi)
    best_src=w6.scaled_source(source['base_w5_source'],best)
    w5_certificate=w5p.issue(best_src)
    if (w5_certificate['outcome']!='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED' or
        not w5_certificate['se2_cover_certified_subject_to_bridge']):
        raise RuntimeError('W6 optimized pose failed W5 exhaustive SE2 check')
    old=F(result['baseline_area_exact']);new=F(result['best_area_exact'])
    complete=result['grid_converged']
    return {'schema':w6.SCHEMA,'scope':w6.SCOPE,'bridge':w6.BRIDGE,
        'source':source,'source_sha256':w0.digest(source),
        'base_source_sha256':w6.BASE_SOURCE_SHA,
        'bracket_lower':result['baseline_lower'],'bracket_upper':result['baseline_upper'],
        'bisection_trials':result['trials'],
        'final_failing_numerator':lo,'final_passing_numerator':hi,
        'dyadic_threshold_located':complete,
        'baseline_area_exact':str(old),'best_area_exact':str(new),
        'area_reduction_exact':str(old-new),
        'area_reduction_fraction_of_baseline':str((old-new)/old),
        'best_w5_certificate':w5_certificate,
        'outcome':('CERTIFIED_FIXED_CATALOG_DYADIC_THRESHOLD' if complete else
                   'CERTIFIED_AREA_IMPROVEMENT_GRID_INCOMPLETE'),
        'se2_curves_covered_subject_to_w3_bridge':True,
        'all_geometries_proved_optimal':False,
        'new_competitive_moser_bound_proved':False,
        'finite_catalog_failure_is_moser_counterexample':False,
        'lean_machine_checked':False,'note':w6.NOTE}
