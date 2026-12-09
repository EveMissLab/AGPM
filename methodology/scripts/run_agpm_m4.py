"""AGPM-M4 deterministic offline certificate replay generator (stdlib only)."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.core import certified_pi
from eml_t2a.agpm.m1_formula import Band,Affine,AllOf,AnyOf,Negate
from eml_t2a.agpm.m3_types import PiMicroCell as Micro,CenterPoint
from eml_t2a.agpm.m4_joint import make_m4_certificate
from eml_t2a.agpm.m4_checker import verify_m4_certificate
Z=(F(0),F(0))

def c(center=Z,n=0,p=0,j=0,q=0,l=0):
    return Micro(center,n,p,j,q,l)

def grid(xlo=0,xhi=4,ylo=0,yhi=1):
    return dict(base=(F(xlo),F(ylo)),step=(F(xhi)-F(xlo),F(yhi)-F(ylo)),level=0,key=(0,0))

def make(name,formula,cells,*,mode='EMPTY',box=None,depth=0,point=None,weights=None,terms=12):
    return name,make_m4_certificate(formula,cells=tuple(cells),mode=mode,
                                    witness=point,weights=weights,pi_terms=terms,
                                    depth=depth,**(box or grid()))

def fixtures():
    xband=Band(0,F(0),F(2))
    strict=Affine((F(1),F(0)),F(-2),'lt')
    near=(certified_pi(1).lower+certified_pi(1).upper)/2
    A=c();B=c((F(6),F(0)));C=c((F(3),F(9,2)))
    return [
        make('01_band_narrow_micro_empty',xband,[c((F(3),F(0)),q=2,l=0)]),
        make('02_affine_mixed_split_empty',strict,[c((F(3),F(0)),q=2,l=0)],depth=1),
        make('03_affine_without_split_unknown',strict,[c((F(3),F(0)),q=2,l=0)],depth=0),
        make('04_formula_empty',Band(0,F(20),F(21)),[c()]),
        make('05_necessary_bands_empty',AllOf(Band(0,F(0),F(1)),Band(0,F(2),F(3))),[c()]),
        make('06_deep_bands_micro_empty',AllOf(Band(0,F(0),F(3)),AllOf(xband,Band(1,F(0),F(1)))),[c((F(3),F(0)),q=2)]),
        make('07_or_not_narrowed_unknown',AnyOf(xband,Band(0,F(3),F(4))),[c((F(3),F(0)),q=2)]),
        make('08_micro_angle_box_empty',Band(0,F(0),F(4)),[c((F(3),F(0)),q=2)],box=grid(0,2,0,1)),
        make('09_micro_radial_too_far_empty',Band(0,F(-10),F(200)),[c()],box=grid(20,21,0,1)),
        make('10_micro_radial_too_near_empty',Band(0,F(0),F(2)),[c(n=2)],box=grid(0,1,0,1)),
        make('11_center_outside_box_empty',Band(0,F(0),F(3)),[CenterPoint(Z)],box=grid(1,2,1,2)),
        make('12_center_formula_false_empty',Affine((F(1),F(0)),F(1),'lt'),[CenterPoint(Z)],box=grid(-3,3,-1,1)),
        make('13_center_point_no_full',Band(0,F(-1),F(2)),[CenterPoint(Z)],mode='FULL',box=grid(-1,1,-1,1)),
        make('14_m3_concentric_radial_empty',Band(0,F(-2),F(10)),[c(n=1,p=1,j=0),c(n=1,p=1,j=1)],box=grid(-2,9,-2,9)),
        make('15_m3_angular_disjoint_empty',Band(0,F(-6),F(6)),[c(n=1,q=2,l=0),c(n=1,q=2,l=1)],box=grid(-6,6,-6,6)),
        make('16_triple_variance_empty',Band(0,F(-2),F(9)),[A,B,C],weights=(F(13,36),F(13,36),F(5,18)),box=grid(-2,9,-2,9)),
        make('17_full_formula_micro',Band(0,F(0),F(5)),[c(q=2)],mode='FULL',box=grid(1,2,1,2)),
        make('18_full_two_centers',Band(0,F(0),F(3)),[c(q=2),c((F(1,10),F(0)),q=2)],mode='FULL',box=grid(1,F(3,2),F(1,2),1)),
        make('19_full_near_center_unknown',Band(0,F(0),F(2)),[c()],mode='FULL',box=grid(0,1,0,1)),
        make('20_joint_source_witness',Band(0,F(0),F(4)),[c(q=2),c((F(1),F(0)),q=2)],mode='WITNESS',point=(F(2),F(1)),box=grid(1,3,0,2)),
        make('21_witness_on_excluded_upper_edge',Band(0,F(0),F(3)),[c()],mode='WITNESS',point=(F(2),F(1)),box=grid(0,2,0,2)),
        make('22_center_not_pi_micro_witness',Band(0,F(-1),F(1)),[c()],mode='WITNESS',point=Z,box=grid(-1,1,-1,1)),
        make('23_center_point_witness',Band(0,F(-1),F(1)),[CenterPoint(Z)],mode='WITNESS',point=Z,box=grid(-1,1,-1,1)),
        make('24_pi_boundary_unresolved',Band(0,near,near+F(1,10**7)),[c(n=1,q=2)],mode='FULL',box=grid(near,near+F(1,10**7),0,F(1,10**7)),terms=1),
        make('25_projective_angle_not_equal_angle',Band(0,F(0),F(6)),[c(n=1,q=6,l=4)],mode='WITNESS',point=(F(4),F(2)),box=grid(0,6,0,4)),
        make('26_translation_symbolic_h_witness',Band(0,F(0),F(4)),[c()],mode='WITNESS',point=(F(2),F(1)),box=grid(0,3,0,2)),
    ]

def run(path=None):
    result={}
    for name,record in fixtures():
        if name in result: raise RuntimeError('duplicate replay fixture')
        verdict=verify_m4_certificate(record)
        if not verdict.accepted: raise RuntimeError('bad producer receipt '+name+': '+verdict.detail)
        result[name]={'certificate':record,'checker_verdict':verdict.verdict}
    obj={'project':'AGPM / EveMissLab','version':'AGPM-M4-v0.1-2026-11-11',
         'scope':'RATIONAL_SOURCE_R2_AND_GRID_AND_PI_MICROCELLS',
         'no_rh_or_grh_claim':True,'no_github_actions':True,'fully_formal_lean_proof':False,
         'native_inner_micro_index_certified':False,
         'count':len(result),'cases':result}
    output=Path(path) if path else ROOT/'evidence'/'AGPM_M4_REFERENCE_REPLAY.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('WROTE',output,'| M4 checked records:',len(result))
    return obj

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
