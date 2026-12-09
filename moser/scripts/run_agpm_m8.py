"""Generate bounded, deterministic AGPM-M8 certificates without CI/network."""
from __future__ import annotations
import json,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m8_elimination import make_m8_certificate
from eml_t2a.agpm.m8_checker import verify_m8_certificate
BASE=((F(1),F(2)),(F(1),F(2)))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
FORM=Band(0,F(0),F(4))
def L(coeffs,bias,rel='le'):
    return LinearBound(tuple(F(x) for x in coeffs),F(bias),rel)
PIECE=(L((1,0,-1),-1),L((-1,0,-1),2),L((0,0,1),-F(1,2),'lt'))

def examples():
    return [
     ('01_projection_empty_affines',dict(mode='PROJECT')),
     ('02_projection_upper_only',dict(mode='PROJECT',constraints=(L((0,0,1),-F(1,2)),))),
     ('03_projection_lower_only',dict(mode='PROJECT',constraints=(L((0,0,-1),F(1,2)),))),
     ('04_projection_zero_coefficient_source',dict(mode='PROJECT',constraints=(L((1,0,0),-2,'lt'),))),
     ('05_projection_strict_equal_conflict',dict(mode='PROJECT',constraints=(L((0,0,-1),0,'lt'),L((0,0,1),0)))),
     ('06_projection_multi_cross',dict(mode='PROJECT',constraints=(L((1,0,-1),-1),L((0,1,-1),-1),L((-1,-1,1),F(1,2))))),
     ('07_projection_highdim',dict(mode='PROJECT',base_axes=BASE+((F(0),F(1)),)*3,constraints=(L((0,0,0,0,0,1),-1,'lt'),))),
     ('08_all_some_unconstrained',dict(mode='ALL_SOME')),
     ('09_all_some_y_equals_zero',dict(mode='ALL_SOME',constraints=(L((0,0,-1),0),L((0,0,1),0)))),
     ('10_all_some_y_equals_half',dict(mode='ALL_SOME',constraints=(L((0,0,-1),F(1,2)),L((0,0,1),-F(1,2))))),
     ('11_all_some_x_dependent_interval',dict(mode='ALL_SOME',fiber_interval=(F(0),F(2)),constraints=(L((1,0,-1),-1),L((-1,0,1),F(1,2),'lt')))),
     ('12_all_some_source_only_full',dict(mode='ALL_SOME',constraints=(L((1,0,0),-2,'lt'),))),
     ('13_all_some_continuum_highdim',dict(mode='ALL_SOME',base_axes=BASE+((F(0),F(1)),)*3,constraints=(L((0,0,0,0,0,1),-1,'lt'),))),
     ('14_all_some_strict_y_zero_unknown',dict(mode='ALL_SOME',constraints=(L((0,0,1),0,'lt'),))),
     ('15_all_some_mixed_source_unknown',dict(mode='ALL_SOME',constraints=(L((1,0,0),-F(3,2)),))),
     ('16_all_some_source_geometry_unknown',dict(mode='ALL_SOME',base_axes=((F(-1),F(1)),BASE[1]))),
     ('17_no_pair_y_at_missing_upper',dict(mode='NO_PAIR',constraints=(L((0,0,-1),1),))),
     ('18_no_pair_y_below_zero_strict',dict(mode='NO_PAIR',constraints=(L((0,0,1),0,'lt'),))),
     ('19_no_pair_y_zero_strict_conflict',dict(mode='NO_PAIR',constraints=(L((0,0,-1),0,'lt'),L((0,0,1),0)))),
     ('20_no_pair_adjacent_open_bounds',dict(mode='NO_PAIR',constraints=(L((0,0,-1),F(1,2)),L((0,0,1),-F(1,2),'lt')))),
     ('21_no_pair_split_different_projection_rows',dict(mode='NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE,depth=1)),
     ('22_no_pair_no_split_budget_unknown',dict(mode='NO_PAIR',fiber_interval=(F(0),F(2)),constraints=PIECE,depth=0)),
     ('23_no_pair_source_geometry_empty',dict(mode='NO_PAIR',base_axes=((F(20),F(21)),BASE[1]))),
     ('24_no_pair_source_only_strict_false',dict(mode='NO_PAIR',constraints=(L((0,0,0),0,'lt'),))),
     ('25_no_pair_possible_unknown',dict(mode='NO_PAIR',constraints=(L((0,0,1),-F(1,2)),))),
     ('26_no_pair_source_formula_far',dict(mode='NO_PAIR',base_axes=((F(-2),F(-1)),BASE[1]))),
     ('27_project_geometry_far_still_reduction',dict(mode='PROJECT',base_axes=((F(20),F(21)),BASE[1]))),
     ('28_all_some_y_open_lower_allowed',dict(mode='ALL_SOME',constraints=(L((0,0,-1),0,'lt'),))),
     ('29_no_pair_x_dependent_equal_strict',dict(mode='NO_PAIR',fiber_interval=(F(0),F(2)),constraints=(L((1,0,-1),-1),L((-1,0,1),1,'lt')))),
     ('30_all_some_incompatible_x_y_unknown',dict(mode='ALL_SOME',constraints=(L((1,0,-1),-1),L((-1,0,1),1,'lt')))),
    ]

def run(path=None):
    rows=[];proofs=unknown=0
    for name,opts in examples():
        kw=dict(base_axes=BASE,fiber_interval=(F(0),F(1)),cells=CELL,depth=1,pi_terms=12)
        kw.update(opts)
        cert=make_m8_certificate(FORM,**kw)
        result=verify_m8_certificate(cert)
        if not result.accepted:raise RuntimeError(f'{name}: {result}')
        unknown+=result.verdict=='UNRESOLVED_ONLY';proofs+=result.verdict!='UNRESOLVED_ONLY'
        rows.append({'id':name,'expected_verdict':result.verdict,'certificate':cert})
        print(f' {name:51s} : {result.verdict}')
    record={'schema':'agpm-m8-fm-fixed-replay-v1','date':'2026-11-11',
       'domain':'R2_TO_R5_BASE_HALFOPEN_X_ONE_REAL_CONTINUOUS_FIBER',
       'rh_proved':False,'mechanical_proof':False,'cases':rows}
    dst=Path(path) if path else ROOT/'evidence/AGPM_M8_REFERENCE_REPLAY.json'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(record,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(f'AGPM-M8 producer + checker: {len(rows)} accepted receipts, {proofs} certificate results, {unknown} UNKNOWN; wrote {dst}')
    return record
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
