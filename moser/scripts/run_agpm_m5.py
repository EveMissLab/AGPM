"""Build deterministic M5 offline replay using candidate producer and independent checker."""
from __future__ import annotations
import json,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell,CenterPoint
from eml_t2a.agpm.m5_search import LinearBound,make_m5_certificate
from eml_t2a.agpm.m5_checker import verify_m5_certificate
Z=(F(0),F(0))

def box(*ranges):return tuple(tuple(F(x) for x in p) for p in ranges)
def lin(coeff,bias,relation='lt'):
    return LinearBound(tuple(F(x) for x in coeff),F(bias),relation)
def micro(center=Z,q=2):return PiMicroCell(center,0,0,0,q,0)

def fixtures():
    src=Band(0,F(0),F(4))
    abc=box((1,2),(1,2),(0,1))
    mixed=box((0,4),(0,1),(0,1))
    six=box((1,2),(1,2),(0,1),(0,1),(0,1),(0,1))
    four=box((1,2),(1,2),(0,1),(0,1))
    center_source=box((-1,1),(-1,1),(0,1))
    out=[
      ('01_affine_highdim_empty',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),0),),mode='EMPTY')),
      ('02_affine_le_positive_empty',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),1,'le'),),mode='EMPTY')),
      ('03_affine_boundary_unresolved',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),0,'le'),),mode='EMPTY')),
      ('04_projected_geometry_empty',dict(axes=box((20,21),(0,1),(0,1)),cells=(micro(),),mode='EMPTY')),
      ('05_mixed_geom_affine_split',dict(axes=mixed,cells=(micro((F(3),F(0))),),constraints=(lin((1,0,0),-2),),mode='EMPTY',depth=1)),
      ('06_mixed_without_split_unknown',dict(axes=mixed,cells=(micro((F(3),F(0))),),constraints=(lin((1,0,0),-2),),mode='EMPTY',depth=0)),
      ('07_highdim_conflict_split',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),F(-1,2)),lin((0,0,-1),F(1,2))),mode='EMPTY',depth=1)),
      ('08_six_dim_empty',dict(axes=six,cells=(micro(),),constraints=(lin((0,0,0,0,0,1),0),),mode='EMPTY')),
      ('09_full_hyperbox',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),-2),),mode='FULL')),
      ('10_full_four_dims',dict(axes=four,cells=(micro(),),constraints=(lin((0,0,1,1),-3),),mode='FULL')),
      ('11_full_affine_unknown',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),F(-1,2)),),mode='FULL')),
      ('12_full_no_affines',dict(axes=abc,cells=(micro(),),mode='FULL')),
      ('13_witness_highdim',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),F(-1,2)),),mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4)))),
      ('14_witness_wrong_z_unknown',dict(axes=abc,cells=(micro(),),constraints=(lin((0,0,1),F(-1,2)),),mode='WITNESS',witness=(F(3,2),F(3,2),F(3,4)))),
      ('15_witness_four_dims',dict(axes=four,cells=(micro(),),constraints=(lin((0,0,1,1),-1),),mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4),F(1,4)))),
      ('16_center_source_witness',dict(axes=center_source,cells=(CenterPoint(Z),),formula=Band(0,F(-1),F(1)),mode='WITNESS',witness=(F(0),F(0),F(1,2)))),
      ('17_center_as_micro_unknown',dict(axes=center_source,cells=(micro(),),formula=Band(0,F(-1),F(1)),mode='WITNESS',witness=(F(0),F(0),F(1,2)))),
      ('18_excluded_upper_edge_unknown',dict(axes=abc,cells=(micro(),),mode='WITNESS',witness=(F(2),F(3,2),F(1,4)))),
      ('19_far_noncenter_micro_unknown',dict(axes=abc,cells=(micro((F(20),F(0))),),mode='WITNESS',witness=(F(3,2),F(3,2),F(1,4)))),
      ('20_two_dim_exact_full',dict(axes=box((1,2),(1,2)),cells=(micro(),),mode='FULL')),
    ]
    for name,kw in out:
        expr=kw.pop('formula',src)
        yield name,make_m5_certificate(expr,**kw)

def run(path=None):
    cases={}
    for name,cert in fixtures():
        r=verify_m5_certificate(cert)
        if not r.accepted: raise RuntimeError(f'bad M5 fixture {name}: {r}')
        cases[name]={'certificate':cert,'checker_verdict':r.verdict}
    obj={'project':'EveMissLab AGPM','version':'AGPM-M5-v0.1-2026-11-11',
         'scope':'FINITE_RATIONAL_R2_PI_MICRO_X_N_AFFINE_NO_RH',
         'no_rh_or_grh_claim':True,'no_github_actions':True,
         'general_theorem_prover':False,'lean_proof':False,
         'target_native_inner_angular_indices_certified':False,
         'count':len(cases),'cases':cases}
    output=Path(path) if path else ROOT/'evidence'/'AGPM_M5_REFERENCE_REPLAY.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf-8')
    print(f'WROTE {output} | AGPM-M5 independently rechecked: {len(cases)}')
    return obj
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
