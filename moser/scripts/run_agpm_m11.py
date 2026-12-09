"""M11 deterministic offline certificates; only M11 evidence is written."""
from __future__ import annotations
import json,sys
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import M10Affine
from eml_t2a.agpm.m11_planner import make_m11_certificate
from eml_t2a.agpm.m11_checker import verify_m11_certificate

BASE=((F(1),F(2)),(F(1),F(2)))
IV=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELLS=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
def L(a,b=0,rel='le'):return LinearBound(tuple(F(t) for t in a),F(b),rel)
OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),L((-1,2,0,1,1),-1),
      L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
OPT4=(L((0,-2,0,2,-2,-1),-1,'lt'),L((2,2,-2,0,-1,2),1),L((1,0,0,-1,-2,2),2))

def cases():
    items=[]
    def add(label,prefix='EEE',mode='PROJECT',**kw):
        items.append((label,prefix,mode,kw))
    prefixes=('EE','EA','AE','AA','EEE','EEA','EAE','EAA',
              'AEE','AEA','AAE','AAA','EEEE','EEAA','EAEA','AAAA')
    for p in prefixes:add('01_direct_'+p,p,policy='DIRECT',probe_limit=8)
    for p in prefixes:add('02_budgeted_'+p,p,policy='BUDGETED',probe_limit=4,reuse_horizon=16)
    for h in (1,2,4,8,16,32):add('03_optimizer3_h'+str(h),constraints=OPT3,reuse_horizon=h)
    for h in (16,256):add('04_optimizer4_h'+str(h),'EEEE',constraints=OPT4,reuse_horizon=h)
    add('05_full_true','EEE','ALL_BASE')
    add('06_no_base_contradiction','EEE','NO_BASE',constraints=(L((0,0,0,0,0),0,'lt'),))
    add('07_source_point_good','EEE','SOURCE_POINT',base_point=(F(3,2),F(3,2)))
    add('08_no_base_unknown','EEE','NO_BASE')
    add('09_source_point_outside','EEE','SOURCE_POINT',base_point=(F(2),F(3,2)))
    add('10_no_base_known_false','EEE','NO_BASE',constraints=(L((0,0,0,0,0),1),))
    add('11_full_false','EEE','ALL_BASE',constraints=(L((0,0,0,0,0),0,'lt'),))
    add('12_mixed_fixed_order','EAEA','PROJECT',constraints=(L((0,0,1,-1,1,-1)),))
    add('13_8D_full','EEEE','ALL_BASE',base_axes=BASE+(IV,IV),
        constraints=(M10Affine((F(0),)*8,F(0)),))
    add('14_full_geometry_unknown','EEEE','ALL_BASE',base_axes=((F(-10),F(1)),BASE[1]))
    assert len(items)==50,len(items)
    return items

def run(destination=None):
    records=[];proof=unknown=selected_alts=0
    for name,prefix,mode,options in cases():
        config=dict(base_axes=BASE,fiber_intervals=(IV,)*len(prefix),cells=CELLS,
                    prefix=prefix,mode=mode,pi_terms=12,depth=1,
                    policy='BUDGETED',probe_limit=4,reuse_horizon=16)
        config.update(options)
        doc=make_m11_certificate(FORM,**config)
        result=verify_m11_certificate(doc)
        if not result.accepted:raise AssertionError((name,result))
        proof+=result.verdict!='UNRESOLVED_ONLY';unknown+=result.verdict=='UNRESOLVED_ONLY'
        selected_alts+=doc['selection']['decision']=='PROXY_AMORTIZED_ALTERNATIVE'
        records.append({'id':name,'expected_verdict':result.verdict,'certificate':doc})
        print(f'{name:40} {result.verdict}')
    payload={'schema':'agpm-m11-offline-cost-aware-reference-replay-v1',
             'date':'2026-11-11','scope':'FINITE_EXACT_RATIONAL_AFFINE_2_TO_4_FIBERS_NO_RH',
             'rh_claim':False,'mechanized_proof':False,
             'cases':records}
    path=Path(destination) if destination else ROOT/'evidence/AGPM_M11_REFERENCE_REPLAY.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(payload,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'M11 cases={len(records)}; certified={proof}; UNKNOWN={unknown}; proxy_alternatives={selected_alts}')
    return len(records),proof,unknown,selected_alts

if __name__=='__main__': run(sys.argv[1] if len(sys.argv)>1 else None)
