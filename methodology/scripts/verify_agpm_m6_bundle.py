"""Verify fixed M6 receipts independently; imports no M6 proof producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m6_checker import verify_m6_certificate
A='ACCEPTED_M6_'
expected={
'01_all_pair_no_affine':A+'ALL_BASE_ALL_FIBERS_PROVED',
'02_all_pair_safe_affine':A+'ALL_BASE_ALL_FIBERS_PROVED',
'03_all_pair_one_fiber_fails':'UNRESOLVED_ONLY',
'04_all_pair_strict_unknown':'UNRESOLVED_ONLY',
'05_no_pair_all_affine_empty':A+'ALL_BASE_NO_FIBER_PROVED',
'06_no_pair_all_geometry_empty':A+'ALL_BASE_NO_FIBER_PROVED',
'07_no_pair_only_one_empty_unknown':'UNRESOLVED_ONLY',
'08_some_pair_y1_witness':A+'EXISTS_PAIR_PROVED',
'09_some_pair_y0_witness':A+'EXISTS_PAIR_PROVED',
'10_some_pair_rejected_by_affine':'UNRESOLVED_ONLY',
'11_some_pair_upper_edge_missing':'UNRESOLVED_ONLY',
'12_some_all_valid_shared_witness':A+'EXISTS_BASE_ALL_FIBERS_PROVED',
'13_some_all_one_fiber_conflict':'UNRESOLVED_ONLY',
'14_all_some_constant':A+'ALL_BASE_SOME_FIBER_PROVED',
'15_all_some_piecewise_split':A+'ALL_BASE_SOME_FIBER_PROVED',
'16_all_some_piecewise_depth0':'UNRESOLVED_ONLY',
'17_all_some_gap_unknown':'UNRESOLVED_ONLY',
'18_all_some_highdim4':A+'ALL_BASE_SOME_FIBER_PROVED',
'19_all_pair_highdim5':A+'ALL_BASE_ALL_FIBERS_PROVED',
'20_no_pair_highdim6':A+'ALL_BASE_NO_FIBER_PROVED',
'21_some_pair_highdim5':A+'EXISTS_PAIR_PROVED',
'22_same_base_disjoint_fibers_unknown':'UNRESOLVED_ONLY',
'23_no_pair_single_fiber':A+'ALL_BASE_NO_FIBER_PROVED',
'24_all_pair_single_fiber':A+'ALL_BASE_ALL_FIBERS_PROVED',
'25_all_some_single_fiber_unknown':'UNRESOLVED_ONLY',
'26_all_some_angular_unresolved':'UNRESOLVED_ONLY',
'27_no_pair_center_vs_micro_empty':A+'ALL_BASE_NO_FIBER_PROVED',
'28_some_pair_no_micro_at_center':'UNRESOLVED_ONLY',
}

def run():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence'/'AGPM_M6_REFERENCE_REPLAY.json'
    obj=json.loads(path.read_text(encoding='utf-8'))
    metadata={'project','version','scope','finite_fiber_only','unquantified_base_is_continuous',
              'not_continuous_fiber_quantifier_elimination','no_rh_or_grh_claim',
              'no_github_actions','general_theorem_prover','lean_proof','count','cases'}
    if (set(obj)!=metadata or obj['version']!='AGPM-M6-v0.1-2026-11-11' or
        obj['scope']!='FINITE_EXPLICIT_LAST_AXIS_FIBERS_CONTINUOUS_BASE_NO_RH' or
        obj['project']!='EveMissLab AGPM' or
        any(obj[k] is not True for k in ('finite_fiber_only','unquantified_base_is_continuous',
                      'not_continuous_fiber_quantifier_elimination','no_rh_or_grh_claim','no_github_actions')) or
        any(obj[k] is not False for k in ('general_theorem_prover','lean_proof')) or
        obj['count']!=len(expected) or set(obj['cases'])!=set(expected)):
        raise RuntimeError('M6 replay metadata or declared domain changed')
    for name,want in expected.items():
        record=obj['cases'][name]
        if type(record) is not dict or set(record)!={'certificate','checker_verdict'}:
            raise RuntimeError(f'malformed M6 case record {name}')
        verdict=verify_m6_certificate(record['certificate'])
        if not verdict.accepted or verdict.verdict!=want or record['checker_verdict']!=want:
            raise RuntimeError(f'{name}: got {verdict}, expected {want}')
        print(f'{name:40s} : {want}')
    print(f'ALL M6 OFFLINE RECEIPTS VERIFIED: {len(expected)} / {len(expected)}')
if __name__=='__main__':run()
