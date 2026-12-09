"""Deterministic M6 explicit-finite-fiber certificate fixture producer.

Evidence generated here is checked by m6_checker without importing this file.
"""
from __future__ import annotations
import json,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell,CenterPoint
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m6_fibers import make_m6_certificate
from eml_t2a.agpm.m6_checker import verify_m6_certificate

O=(F(0),F(0))
def B(*segments):return tuple(tuple(F(x) for x in seg) for seg in segments)
def L(coeff,bias,relation='le'):
    return LinearBound(tuple(F(x) for x in coeff),F(bias),relation)
def M(center=O,q=2):return PiMicroCell(center,0,0,0,q,0)
G=(M(),)
TWO=(F(0),F(1))
BASE=B((1,2),(1,2))
THREE=B((1,2),(1,2),(0,1))
FOUR=B((1,2),(1,2),(0,1),(0,1))
FIVE=B((1,2),(1,2),(0,1),(0,1),(0,1))
FORM=Band(0,F(0),F(4))
# For y=0, x∈[1,3/2]; for y=1, x∈[3/2,2].
PIECE=(L((1,0,-1),F(-3,2)), L((-1,0,1),F(1,2)))


def fixtures():
    out=[
        ('01_all_pair_no_affine',dict(mode='ALL_PAIR')),
        ('02_all_pair_safe_affine',dict(mode='ALL_PAIR',constraints=(L((1,0,0),-3),))),
        ('03_all_pair_one_fiber_fails',dict(mode='ALL_PAIR',constraints=(L((0,0,1),F(-1,2)),))),
        ('04_all_pair_strict_unknown',dict(mode='ALL_PAIR',constraints=(L((1,0,0),-2,'lt'),))),
        ('05_no_pair_all_affine_empty',dict(mode='NO_PAIR',constraints=(L((0,0,1),1),))),
        ('06_no_pair_all_geometry_empty',dict(mode='NO_PAIR',base_axes=B((20,21),(0,1)))),
        ('07_no_pair_only_one_empty_unknown',dict(mode='NO_PAIR',constraints=(L((0,0,1),F(-1,2)),))),
        ('08_some_pair_y1_witness',dict(mode='SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(1))),
        ('09_some_pair_y0_witness',dict(mode='SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(0))),
        ('10_some_pair_rejected_by_affine',dict(mode='SOME_PAIR',point=(F(3,2),F(3,2)),selected_fiber=F(1),constraints=(L((0,0,1),0,'lt'),))),
        ('11_some_pair_upper_edge_missing',dict(mode='SOME_PAIR',point=(F(2),F(3,2)),selected_fiber=F(0))),
        ('12_some_all_valid_shared_witness',dict(mode='SOME_ALL',point=(F(3,2),F(3,2)))),
        ('13_some_all_one_fiber_conflict',dict(mode='SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),F(-1,2)),))),
        ('14_all_some_constant',dict(mode='ALL_SOME')),
        ('15_all_some_piecewise_split',dict(mode='ALL_SOME',constraints=PIECE,depth=2)),
        ('16_all_some_piecewise_depth0',dict(mode='ALL_SOME',constraints=PIECE,depth=0)),
        ('17_all_some_gap_unknown',dict(mode='ALL_SOME',constraints=(L((1,0,-1),-F(5,4)),L((-1,0,1),F(3,4))),depth=2)),
        ('18_all_some_highdim4',dict(mode='ALL_SOME',base_axes=THREE,
                                      constraints=(L((0,0,1,0),-2),),depth=1)),
        ('19_all_pair_highdim5',dict(mode='ALL_PAIR',base_axes=FOUR,
                                      constraints=(L((0,0,1,1,0),-3),))),
        ('20_no_pair_highdim6',dict(mode='NO_PAIR',base_axes=FIVE,
                                      constraints=(L((0,0,0,0,1,0),1),))),
        ('21_some_pair_highdim5',dict(mode='SOME_PAIR',base_axes=FOUR,
                                     point=(F(3,2),F(3,2),F(1,4),F(1,4)),selected_fiber=F(0),
                                     constraints=(L((0,0,1,1,0),-1),))),
        ('22_same_base_disjoint_fibers_unknown',dict(mode='SOME_ALL',point=(F(3,2),F(3,2)),
                                       constraints=(L((0,0,1),F(-1,2)),))),
        ('23_no_pair_single_fiber',dict(mode='NO_PAIR',fibers=(F(1),),
                                       constraints=(L((0,0,1),0,'lt'),))),
        ('24_all_pair_single_fiber',dict(mode='ALL_PAIR',fibers=(F(0),))),
        ('25_all_some_single_fiber_unknown',dict(mode='ALL_SOME',fibers=(F(0),),constraints=PIECE,depth=1)),
        ('26_all_some_angular_unresolved',dict(mode='ALL_SOME',cells=(M(q=6),),depth=1)),
        ('27_no_pair_center_vs_micro_empty',dict(mode='NO_PAIR',base_axes=B((-1,1),(-1,1)),
                                      cells=(CenterPoint((F(8),F(8))),))),
        ('28_some_pair_no_micro_at_center',dict(mode='SOME_PAIR',base_axes=B((-1,1),(-1,1)),
                                      point=(F(0),F(0)),selected_fiber=F(1))),
    ]
    for name,kw in out:
        opts=dict(base_axes=BASE,fibers=TWO,cells=G,pi_terms=12)
        opts.update(kw)
        yield name,make_m6_certificate(FORM,**opts)


def run(path=None):
    cases={}
    for name,certificate in fixtures():
        result=verify_m6_certificate(certificate)
        if not result.accepted:
            raise RuntimeError(f'M6 generated invalid {name}: {result}')
        cases[name]={'certificate':certificate,'checker_verdict':result.verdict}
    obj={'project':'EveMissLab AGPM','version':'AGPM-M6-v0.1-2026-11-11',
         'scope':'FINITE_EXPLICIT_LAST_AXIS_FIBERS_CONTINUOUS_BASE_NO_RH',
         'finite_fiber_only':True,'unquantified_base_is_continuous':True,
         'not_continuous_fiber_quantifier_elimination':True,
         'no_rh_or_grh_claim':True,'no_github_actions':True,
         'general_theorem_prover':False,'lean_proof':False,
         'count':len(cases),'cases':cases}
    output=Path(path) if path else ROOT/'evidence'/'AGPM_M6_REFERENCE_REPLAY.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'WROTE {output} | AGPM-M6 independently rechecked: {len(cases)}')
    return obj
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
