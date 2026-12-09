"""Deterministic AGPM-M3 example receipts. Standard library, offline."""
from __future__ import annotations
import json
from pathlib import Path
import sys
from fractions import Fraction as F

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.core import certified_pi
from eml_t2a.agpm.m3_types import PiMicroCell as Micro, CenterPoint
from eml_t2a.agpm.m3_micro import make_m3_certificate
from eml_t2a.agpm.m3_checker import verify_m3_certificate

Z=(F(0),F(0))
def c(*,center=Z,n=0,p=0,j=0,q=0,l=0):
    return Micro(center,n,p,j,q,l)

def case(name,mode,cells,*,point=None,weights=None,terms=12):
    return name,make_m3_certificate(mode,tuple(cells),point=point,weights=weights,pi_terms=terms)


def cases():
    A=c();B=c(center=(F(6),F(0)));C=c(center=(F(3),F(9,2)))
    pi=certified_pi(1)
    near=(pi.lower+pi.upper)/2
    return [
        case('axis_positive_x','JOINT_WITNESS',[c(n=1,q=2,l=0)],point=(F(4),F(0))),
        case('axis_positive_y','JOINT_WITNESS',[c(n=1,q=2,l=1)],point=(F(0),F(4))),
        case('quarter_boundary_wrong_cell','JOINT_WITNESS',[c(n=1,q=2,l=0)],point=(F(0),F(4))),
        case('rational_sector_q6_witness','JOINT_WITNESS',[c(n=1,q=6,l=5)],point=(F(4),F(2))),
        case('rational_sector_q6_wrong_if_uniform','JOINT_WITNESS',[c(n=1,q=6,l=4)],point=(F(4),F(2))),
        case('micro_radial_witness','JOINT_WITNESS',[c(n=1,p=2,j=1)],point=(F(4),F(0))),
        case('micro_radial_not_member','JOINT_WITNESS',[c(n=1,p=2,j=1)],point=(F(5),F(0))),
        case('center_only_witness','JOINT_WITNESS',[CenterPoint(Z)],point=Z),
        case('center_not_micro','JOINT_WITNESS',[c()],point=Z),
        case('near_pi_unresolved','JOINT_WITNESS',[c(n=1)],point=(near,F(0)),terms=1),
        case('shifted_center_joint','JOINT_WITNESS',[
            c(n=1),c(center=(F(1),F(0)),n=0)],point=(F(4),F(0))),
        case('outer_distant_empty','JOINT_EMPTY',[c(),c(center=(F(7),F(0)))]),
        case('inner_offset_gap_empty','JOINT_EMPTY',[c(),c(center=(F(1),F(0)),n=2)]),
        case('concentric_half_open_touch_empty','JOINT_EMPTY',[c(n=1,p=1,j=0),c(n=1,p=1,j=1)]),
        case('concentric_sector_empty','JOINT_EMPTY',[c(n=1,q=2,l=0),c(n=1,q=2,l=1)]),
        case('different_centers_exact_points_empty','JOINT_EMPTY',[CenterPoint(Z),CenterPoint((F(1),F(0)))]),
        case('center_excluded_from_micro_empty','JOINT_EMPTY',[CenterPoint(Z),c()]),
        case('center_outside_offset_micro_empty','JOINT_EMPTY',[CenterPoint(Z),c(center=(F(10),F(0)))]),
        case('triple_pair_AB_witness','JOINT_WITNESS',[A,B],point=(F(3),F(0))),
        case('triple_pair_AC_witness','JOINT_WITNESS',[A,C],point=(F(3,2),F(9,4))),
        case('triple_pair_BC_witness','JOINT_WITNESS',[B,C],point=(F(9,2),F(9,4))),
        case('triple_joint_variance_empty','JOINT_EMPTY',[A,B,C],weights=(F(13,36),F(13,36),F(5,18))),
        case('near_center_unknown_not_empty','JOINT_EMPTY',[c(),c(center=(F(1),F(0)))]),
    ]


def run(output=None):
    records={}
    for name, cert in cases():
        if name in records:
            raise RuntimeError('duplicate fixture')
        result=verify_m3_certificate(cert)
        if not result.accepted:
            raise RuntimeError(f'M3 producer failed independent rule check: {name}: {result.detail}')
        records[name]={'certificate':cert,'checker_verdict':result.verdict}
    obj={'project':'AGPM / EveMissLab','version':'2026-11-11-m3-rational-microcells',
         'source_scope':'RATIONAL_R2_PI_MICRO_L1_SECTOR',
         'no_rh_or_grh_claim':True,'no_github_actions':True,
         'fully_formal_lean_proof':False,
         'equal_angle_dyadic_sectors_claimed':False,
         'native_inner_micro_index_certified':False,
         'count':len(records),'cases':records}
    dst=Path(output) if output else ROOT/'evidence'/'AGPM_M3_REFERENCE_REPLAY.json'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf-8')
    print('WROTE',dst,'| M3 independent accepted records:',len(records))
    return obj

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
