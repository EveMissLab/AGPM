"""Produce M10 deterministic offline evidence; independent checker required."""
from __future__ import annotations
import json,sys
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import make_m10_certificate,M10Affine
from eml_t2a.agpm.m10_checker import verify_m10_certificate

BASE=((F(1),F(2)),(F(1),F(2)))
FIB=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELLS=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)

def C(a,b=0,rel='le'):return LinearBound(tuple(F(v) for v in a),F(b),rel)
OPT3=(C((1,-1,-1,-1,-1),1,'lt'),C((-1,1,1,-1,1)),C((-1,2,0,1,1),-1),
      C((0,-2,1,1,-2)),C((1,-1,1,0,1),1,'lt'))
OPT4=(C((0,-2,0,2,-2,-1),-1,'lt'),C((2,2,-2,0,-1,2),1),
      C((1,0,0,-1,-2,2),2))
Y_LT_Z=C((0,0,1,-1,0),0,'lt')

def cases():
    items=[]
    def add(label,prefix,mode,**cfg):items.append((label,prefix,mode,cfg))
    for p in ('EE','EA','AE','AA'):add('01_two_projection_'+p,p,'PROJECT')
    for n in range(8):
        p=''.join('E' if n & (1<<j) else 'A' for j in range(3))
        add('02_three_projection_'+p,p,'PROJECT')
    for n in range(16):
        p=''.join('E' if n & (1<<j) else 'A' for j in range(4))
        add('03_four_projection_'+p,p,'PROJECT')
    for p in ('EE','EA','AE','AA'):
        add('04_two_y_lt_z_'+p,p,'ALL_BASE',constraints=(C((0,0,1,-1),0,'lt'),))
    for p in ('EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA'):
        add('05_three_y_lt_z_'+p,p,'ALL_BASE',constraints=(Y_LT_Z,))
    for p in ('EEE','AAA','EAE','AEE'):
        add('06_three_impossible_'+p,p,'NO_BASE',constraints=(C((0,0,0,0,0),0,'lt'),))
    add('07_source_point','AEA','SOURCE_POINT',base_point=(F(3,2),F(3,2)))
    add('08_explicit_all_e','EEE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),fiber_points=(F(1,2),)*3)
    add('09_wrong_fiber_tuple','EEE','EXPLICIT_TUPLE',base_point=(F(3,2),F(3,2)),fiber_points=(F(1),F(1,2),F(1,2)))
    add('10_optimization_3_e','EEE','PROJECT',constraints=OPT3)
    add('11_optimization_4_e','EEEE','PROJECT',constraints=OPT4)
    s=(C((1,0,0,0,0),-F(3,2),'lt'),C((-1,0,0,0,0),F(3,2)))
    add('12_no_with_split','EEE','NO_BASE',constraints=s,depth=1)
    add('13_no_without_split','EEE','NO_BASE',constraints=s,depth=0)
    add('14_fiber_alternation_fails','EAE','NO_BASE',constraints=(C((0,0,-1,1,0)),))
    add('15_7D_input','EAE','ALL_BASE',base_axes=BASE+(FIB,FIB),
        constraints=(M10Affine((F(0),)*7,F(0)),))
    add('16_8D_input','EEEE','ALL_BASE',base_axes=BASE+(FIB,FIB),\
        constraints=(M10Affine((F(0),)*8,F(0)),))
    add('17_unknown_true_no','AEA','NO_BASE')
    assert len(items)==55,len(items)
    return items

def run(destination=None):
    records=[];proof=unknown=0
    for name,prefix,mode,config in cases():
        opts=dict(base_axes=BASE,fiber_intervals=(FIB,)*len(prefix),cells=CELLS,
                  prefix=prefix,mode=mode,pi_terms=12,depth=1)
        opts.update(config)
        certificate=make_m10_certificate(FORM,**opts)
        checked=verify_m10_certificate(certificate)
        if not checked.accepted:raise AssertionError((name,checked))
        proof+=checked.verdict!='UNRESOLVED_ONLY';unknown+=checked.verdict=='UNRESOLVED_ONLY'
        records.append({'id':name,'expected_verdict':checked.verdict,'certificate':certificate})
        print(f'{name:48} {checked.verdict}')
    payload={'schema':'agpm-m10-finite-multifiber-reference-replay-v1',
             'date':'2026-11-11','scope':'BOUNDED_RATIONAL_AFFINE_2_TO_4_REAL_FIBERS',
             'rh_claim':False,'mechanized_proof':False,'cases':records}
    dest=Path(destination) if destination is not None else ROOT/'evidence/AGPM_M10_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(f'M10 reference cases={len(records)}; scoped_proof={proof}; UNKNOWN={unknown}')
    return len(records),proof,unknown

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
