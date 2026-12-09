"""Offline AGPM-M7 deterministic *candidate* certificate fixture generation.
All entries are passed to the independent M7 checker before archival.
"""
from __future__ import annotations
import json,sys
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m7_continuum import make_m7_certificate
from eml_t2a.agpm.m7_checker import verify_m7_certificate

BASE=((F(1),F(2)),(F(1),F(2)))
MICRO=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
FORM=Band(0,F(0),F(4))

def L(co,bias,relation='le'):
    return LinearBound(tuple(F(z) for z in co),F(bias),relation)

def FIB():return (F(0),F(1))
def record(mode='ALL_SOME',**kw):
    p=dict(base_axes=BASE,fiber_interval=FIB(),cells=MICRO,mode=mode,
           constraints=(),depth=2,pi_terms=12)
    p.update(kw)
    return make_m7_certificate(FORM,**p)

def examples():
    piece=(L((1,0,-1),-1),L((-1,0,1),F(3,4)))
    affine=(L((1,0,-1),-1),L((-1,0,1),F(1,2),'lt'))
    badpair=(L((0,0,-1),1),L((0,0,1),-1,'lt'))
    base3=BASE+((F(0),F(1)),)
    base4=base3+((F(-1),F(1)),)
    base5=base3+((F(0),F(1)),)*2
    return [
      ('01_all_pair_unrestricted_real_fiber',dict(mode='ALL_PAIR')),
      ('02_all_pair_strict_unattained_top',dict(mode='ALL_PAIR',constraints=(L((0,0,1),-1,'lt'),))),
      ('03_all_pair_strict_at_included_endpoint_unknown',dict(mode='ALL_PAIR',constraints=(L((0,0,-1),0,'lt'),))),
      ('04_all_pair_both_source_and_fiber_open_tops',dict(mode='ALL_PAIR',constraints=(L((1,0,1),-3,'lt'),))),
      ('05_no_pair_lt_at_included_bottom',dict(mode='NO_PAIR',constraints=(L((0,0,1),0,'lt'),))),
      ('06_no_pair_le_at_missing_top',dict(mode='NO_PAIR',constraints=(L((0,0,-1),1),))),
      ('07_no_pair_two_row_elimination',dict(mode='NO_PAIR',fiber_interval=(F(0),F(2)),constraints=badpair)),
      ('08_no_pair_source_geometry_excluded',dict(mode='NO_PAIR',base_axes=((F(20),F(21)),(F(0),F(1))))),
      ('09_no_pair_some_allowed_y_unknown',dict(mode='NO_PAIR',constraints=(L((0,0,1),0),))),
      ('10_exists_pair_explicit_real',dict(mode='SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(1,3))),
      ('11_exists_pair_invalid_geometric_point',dict(mode='SOME_PAIR',point=(F(3),F(3)),fiber_point=F(1,3))),
      ('12_exists_pair_missing_source_upper_edge',dict(mode='SOME_PAIR',point=(F(2),F(3,2)),fiber_point=F(1,2))),
      ('13_exists_base_all_y_strict_missing_top',dict(mode='SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),-1,'lt'),))),
      ('14_exists_base_all_y_one_countervalue',dict(mode='SOME_ALL',point=(F(3,2),F(3,2)),constraints=(L((0,0,1),0),))),
      ('15_all_base_exists_real_affine_section',dict(mode='ALL_SOME',fiber_interval=(F(0),F(2)),constraints=affine)),
      ('16_all_base_exists_real_constant_pieces',dict(mode='ALL_SOME',fiber_interval=(F(0),F(2)),constraints=piece,selector_policy='CONSTANT',depth=2)),
      ('17_all_base_exists_real_constant_no_budget',dict(mode='ALL_SOME',fiber_interval=(F(0),F(2)),constraints=piece,selector_policy='CONSTANT',depth=0)),
      ('18_all_base_exists_real_affine_no_budget',dict(mode='ALL_SOME',fiber_interval=(F(0),F(2)),constraints=affine,depth=0)),
      ('19_all_pair_highdim_four',dict(mode='ALL_PAIR',base_axes=base4,constraints=(L((0,0,1,1,0),-3),))),
      ('20_all_some_highdim_three',dict(mode='ALL_SOME',base_axes=base3,constraints=(L((0,0,0,-1),0),L((0,0,0,1),-1,'lt')))),
      ('21_some_all_highdim_five',dict(mode='SOME_ALL',base_axes=base5,point=(F(3,2),F(3,2),F(1,2),F(1,2),F(1,2)),constraints=(L((0,0,0,0,0,1),-1,'lt'),))),
      ('22_no_pair_highdim_exclusion',dict(mode='NO_PAIR',base_axes=base5,constraints=(L((0,0,0,0,0,1),0,'lt'),))),
      ('23_all_pair_quarter_y_fail',dict(mode='ALL_PAIR',constraints=(L((0,0,1),-F(1,4)),))),
      ('24_no_pair_possible_conjunction_unknown',dict(mode='NO_PAIR',constraints=(L((0,0,1),-F(1,2)),))),
      ('25_all_some_strict_fiber_at_top',dict(mode='ALL_SOME',constraints=(L((0,0,1),-1,'lt'),))),
      ('26_all_some_incompatible_linear_bands_unknown',dict(mode='ALL_SOME',constraints=badpair)),
      ('27_all_pair_pure_source_geometry_far_unknown',dict(mode='ALL_PAIR',base_axes=((F(20),F(21)),(F(0),F(1))))),
      ('28_all_some_strict_y_positive',dict(mode='ALL_SOME',constraints=(L((0,0,-1),0,'lt'),))),
      ('29_some_pair_y_zero_included',dict(mode='SOME_PAIR',point=(F(3,2),F(3,2)),fiber_point=F(0))),
      ('30_no_pair_constant_contradiction',dict(mode='NO_PAIR',constraints=(L((0,0,0),1),))),
    ]

def run(destination=None):
    rows=[]
    for name,opts in examples():
        cert=record(**opts)
        check=verify_m7_certificate(cert)
        if not check.accepted:raise RuntimeError(f'{name} independently rejected: {check}')
        rows.append({'id':name,'expected_verdict':check.verdict,'certificate':cert})
        print(f'  {name:53s} {check.verdict}')
    data={'schema':'agpm-m7-real-fiber-fixed-replay-v1','date':'2026-11-11',
          'domain':'RATIONAL_BASE_BOX_X_CONTINUOUS_REAL_HALF_OPEN_FIBER',
          'rh_proved':False,'mechanical_proof':False,'cases':rows}
    path=Path(destination) if destination is not None else ROOT/'evidence/AGPM_M7_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(f'AGPM-M7 produced and independently rechecked: {len(rows)} / {len(rows)}; saved {path}')
    return data
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
