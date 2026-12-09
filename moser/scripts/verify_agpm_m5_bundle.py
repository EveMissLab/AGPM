"""Independent M5 replay-checker entrypoint; does not import M5 producer."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m5_checker import verify_m5_certificate
EXPECTED={
'01_affine_highdim_empty':'ACCEPTED_M5_EMPTY_PROVED',
'02_affine_le_positive_empty':'ACCEPTED_M5_EMPTY_PROVED',
'03_affine_boundary_unresolved':'UNRESOLVED_ONLY',
'04_projected_geometry_empty':'ACCEPTED_M5_EMPTY_PROVED',
'05_mixed_geom_affine_split':'ACCEPTED_M5_EMPTY_PROVED',
'06_mixed_without_split_unknown':'UNRESOLVED_ONLY',
'07_highdim_conflict_split':'ACCEPTED_M5_EMPTY_PROVED',
'08_six_dim_empty':'ACCEPTED_M5_EMPTY_PROVED',
'09_full_hyperbox':'ACCEPTED_M5_FULL_PROVED',
'10_full_four_dims':'ACCEPTED_M5_FULL_PROVED',
'11_full_affine_unknown':'UNRESOLVED_ONLY',
'12_full_no_affines':'ACCEPTED_M5_FULL_PROVED',
'13_witness_highdim':'ACCEPTED_M5_WITNESS_PROVED',
'14_witness_wrong_z_unknown':'UNRESOLVED_ONLY',
'15_witness_four_dims':'ACCEPTED_M5_WITNESS_PROVED',
'16_center_source_witness':'ACCEPTED_M5_WITNESS_PROVED',
'17_center_as_micro_unknown':'UNRESOLVED_ONLY',
'18_excluded_upper_edge_unknown':'UNRESOLVED_ONLY',
'19_far_noncenter_micro_unknown':'UNRESOLVED_ONLY',
'20_two_dim_exact_full':'ACCEPTED_M5_FULL_PROVED'}

def run():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'evidence'/'AGPM_M5_REFERENCE_REPLAY.json'
    doc=json.loads(path.read_text(encoding='utf-8'))
    if (doc.get('version')!='AGPM-M5-v0.1-2026-11-11' or
            doc.get('scope')!='FINITE_RATIONAL_R2_PI_MICRO_X_N_AFFINE_NO_RH' or
            doc.get('no_rh_or_grh_claim') is not True or doc.get('lean_proof') is not False or
            doc.get('count')!=len(EXPECTED) or set(doc.get('cases',{}))!=set(EXPECTED)):
        raise RuntimeError('M5 replay metadata, count, or fixture IDs incorrect')
    for name,want in EXPECTED.items():
        r=doc['cases'][name]
        if type(r) is not dict or set(r)!={'certificate','checker_verdict'}:
            raise RuntimeError('malformed M5 record '+name)
        checked=verify_m5_certificate(r['certificate'])
        if not checked.accepted or checked.verdict!=want or r['checker_verdict']!=want:
            raise RuntimeError(f'{name}: M5 independent verifier {checked} expected {want}')
        print(f'{name:37s} : {checked.verdict}')
    print(f'ALL M5 OFFLINE RECEIPTS VERIFIED: {len(EXPECTED)} / {len(EXPECTED)}')
if __name__=='__main__':run()
