"""Deterministically produce AGPM-M9 finite offline evidence; no network/CI."""
from __future__ import annotations
import json,sys
from pathlib import Path
from fractions import Fraction as F
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m9_mixed import make_m9_certificate
from eml_t2a.agpm.m9_checker import verify_m9_certificate
B=((F(1),F(2)),(F(1),F(2)))
A=Band(0,F(0),F(4))
C=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
IV=(F(0),F(1))
def L(a,b=0,rel='le'):
    return LinearBound(tuple(F(x) for x in a),F(b),rel)
Y_LT_Z=(L((0,0,1,-1),0,'lt'),)
Y_LE_Z=(L((0,0,1,-1)),)
Y_EQ_Z=(L((0,0,1,-1)),L((0,0,-1,1)))
PIECE=(L((1,0,-1,0),-1),L((-1,0,-1,0),2),L((0,0,1,0),-F(1,2),'lt'))


def examples():
    data=[]
    def add(name,**opts):data.append((name,opts))
    for p in ('EE','EA','AE','AA'):
        add('01_project_empty_'+p,prefix=p,mode='PROJECT')
    for p in ('EE','EA','AE','AA'):
        add('02_project_y_lt_z_'+p,prefix=p,mode='PROJECT',constraints=Y_LT_Z)
    for p in ('EE','EA','AE','AA'):
        add('03_all_base_y_lt_z_'+p,prefix=p,mode='ALL_BASE',constraints=Y_LT_Z)
    for p in ('EE','EA','AE','AA'):
        add('04_no_base_y_lt_z_'+p,prefix=p,mode='NO_BASE',constraints=Y_LT_Z)
    for p in ('EE','EA','AE','AA'):
        add('05_all_base_y_le_z_'+p,prefix=p,mode='ALL_BASE',constraints=Y_LE_Z)
    for p in ('EE','EA','AE','AA'):
        add('06_no_base_y_le_z_'+p,prefix=p,mode='NO_BASE',constraints=Y_LE_Z)
    add('07_upper_unattained_strict_all',prefix='AA',mode='ALL_BASE',constraints=(L((0,0,0,1),-1,'lt'),))
    add('08_lower_attained_strict_no',prefix='AA',mode='NO_BASE',constraints=(L((0,0,0,-1),0,'lt'),))
    add('09_upper_missing_no_e',prefix='EE',mode='NO_BASE',constraints=(L((0,0,0,-1),1),))
    add('10_fiber_midpoint_exists',prefix='EE',mode='ALL_BASE',constraints=(L((0,0,0,-1),F(1,2)),L((0,0,0,1),-F(1,2))))
    add('11_strict_midpoint_empty',prefix='EE',mode='NO_BASE',constraints=(L((0,0,0,-1),F(1,2)),L((0,0,0,1),-F(1,2),'lt')))
    add('12_source_point_mixed',prefix='AE',mode='SOURCE_POINT',constraints=Y_LT_Z,base_point=(F(3,2),F(3,2)))
    add('13_source_point_wrong_unknown',prefix='AE',mode='SOURCE_POINT',constraints=Y_LT_Z,base_point=(F(0),F(0)))
    add('14_explicit_witness',prefix='EE',mode='EXPLICIT_TRIPLE',constraints=Y_LT_Z,base_point=(F(3,2),F(3,2)),y=F(1,4),z=F(3,4))
    add('15_explicit_wrong_unknown',prefix='EE',mode='EXPLICIT_TRIPLE',constraints=Y_LT_Z,base_point=(F(3,2),F(3,2)),y=F(3,4),z=F(1,4))
    add('16_source_geometry_empty',prefix='EE',mode='NO_BASE',base_axes=((F(20),F(21)),B[1]))
    add('17_source_geometry_unknown',prefix='AE',mode='ALL_BASE',base_axes=((F(-1),F(1)),B[1]))
    add('18_two_stage_split_empty',prefix='EE',mode='NO_BASE',fiber_y=(F(0),F(2)),constraints=PIECE,depth=1)
    add('19_two_stage_no_split_unknown',prefix='EE',mode='NO_BASE',fiber_y=(F(0),F(2)),constraints=PIECE,depth=0)
    add('20_four_dim_mixed_all',prefix='AE',mode='ALL_BASE',base_axes=B+(IV,IV),constraints=(L((0,0,0,0,1,-1),0,'lt'),))
    add('21_eq_line_exists_for_every_y',prefix='AE',mode='ALL_BASE',constraints=Y_EQ_Z)
    add('22_eq_line_no_uniform_y',prefix='EA',mode='NO_BASE',constraints=Y_EQ_Z)
    add('23_source_only_false',prefix='AA',mode='NO_BASE',constraints=(L((0,0,0,0),0,'lt'),))
    add('24_project_highdim_EA',prefix='EA',mode='PROJECT',base_axes=B+(IV,IV),constraints=(L((0,0,0,0,1,-1),0,'lt'),))
    assert len(data)==42,len(data)
    return data


def run(path=None):
    output=[];proof_count=unknown_count=0
    for rid,config in examples():
        kw=dict(base_axes=B,fiber_y=IV,fiber_z=IV,cells=C,pi_terms=12,depth=1)
        kw.update(config)
        receipt=make_m9_certificate(A,**kw)
        outcome=verify_m9_certificate(receipt)
        if not outcome.accepted:raise RuntimeError(f'{rid}: {outcome}')
        proof_count+=outcome.verdict!='UNRESOLVED_ONLY'
        unknown_count+=outcome.verdict=='UNRESOLVED_ONLY'
        output.append({'id':rid,'expected_verdict':outcome.verdict,'certificate':receipt})
        print(f'{rid:48s} {outcome.verdict}')
    record={'schema':'agpm-m9-two-real-fibers-fixed-replay-v1',
            'date':'2026-11-11','scope':'FINITE_TWO_REAL_FIBERS_RATIONAL_AFFINE',
            'mechanical_proof':False,'rh_proved':False,'cases':output}
    dst=Path(path) if path else BASE/'evidence/AGPM_M9_REFERENCE_REPLAY.json'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(record,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(f'AGPM M9: {len(output)}/{len(output)} checked; valid scoped certificates={proof_count}, UNKNOWN={unknown_count}')
    return len(output),proof_count,unknown_count

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
