"""Generate deterministic M12 receipts; no network; writes only M12 evidence."""
from __future__ import annotations
import json, sys
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import M10Affine
from eml_t2a.agpm.m12_cost_audit import make_m12_receipt
from eml_t2a.agpm.m12_checker import verify_m12_receipt
BASE=((F(1),F(2)),)*2
IV=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELLS=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)
def L(a,b=0,r='le'):return LinearBound(tuple(F(q) for q in a),F(b),r)
OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),
      L((-1,2,0,1,1),-1),L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
OPT4=(L((0,-2,0,2,-2,-1),-1,'lt'),L((2,2,-2,0,-1,2),1),L((1,0,0,-1,-2,2),2))

def cases():
    items=[]
    prefixes=('EE','EA','AE','AA','EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA','EEEE','EEAA','EAEA','AAAA')
    for p in prefixes:
        items.append(('base_'+p,p,'PROJECT',{'reuse_horizon':16}))
    for p in prefixes[:10]:
        items.append(('h1_'+p,p,'PROJECT',{'reuse_horizon':1}))
    for h in (4,7,16,64,256):
        items.append(('optim3_h'+str(h),'EEE','PROJECT',{'constraints':OPT3,'reuse_horizon':h}))
    items.append(('optim4_h100','EEEE','PROJECT',{'constraints':OPT4,'reuse_horizon':100}))
    items.append(('all_base','EEE','ALL_BASE',{}))
    items.append(('no_base_contradiction','EEE','NO_BASE',{'constraints':(L((0,0,0,0,0),0,'lt'),)}))
    items.append(('source_point','EEE','SOURCE_POINT',{'base_point':(F(3,2),)*2}))
    items.append(('unknown_no_base','EEE','NO_BASE',{}))
    items.append(('eight_axis_source','EEEE','ALL_BASE',{'base_axes':BASE+(IV,IV),'constraints':(M10Affine((F(0),)*8,F(0)),)}))
    assert len(items)==37,len(items)
    return items

def run(destination=None):
    rows=[];proofcounts={'DIRECT':0,'BUDGETED':0,'EXHAUSTIVE':0};unknowncounts={k:0 for k in proofcounts};winners={}
    for name,prefix,mode,opt in cases():
        cfg={'base_axes':BASE,'fiber_intervals':(IV,)*len(prefix),'cells':CELLS,
             'prefix':prefix,'mode':mode,'reuse_horizon':16,'probe_limit':4,
             'pi_terms':12,'depth':1}
        cfg.update(opt)
        receipt=make_m12_receipt(FORM,**cfg)
        res=verify_m12_receipt(receipt)
        if not res.accepted:raise AssertionError((name,res))
        for policy,cert in receipt['methods'].items():
            count=unknowncounts if cert['claim']=='UNKNOWN' else proofcounts
            count[policy]+=1
        champ=receipt['audit']['least_modeled_cost_if_comparable'] or 'NOT_COMPARABLE'
        winners[champ]=winners.get(champ,0)+1
        rows.append({'id':name,'expected_verdict':res.verdict,'receipt':receipt})
        print(f'{name:34s} {res.verdict:28s} model_best={champ}')
    payload={'schema':'agpm-m12-deterministic-cross-strategy-replay-v1',
             'date':'2026-11-11','scope':'RATIONAL_AFFINE_BOUNDED_COST_AUDIT_NO_RH',
             'rh_claim':False,'machine_proof_claim':False,'measured_speedup_claim':False,
             'cases':rows}
    dest=Path(destination) if destination else ROOT/'evidence/AGPM_M12_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(payload,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    summary={'schema':'agpm-m12-deterministic-validation-summary-v1',
             'cases':len(rows),'proof_receipt_counts':proofcounts,'unknown_receipt_counts':unknowncounts,
             'proxy_best_counts':winners,'all_receipts_accepted':True,
             'profile_outside_deterministic_manifest':True,'lean_checked':False,'rh_proved':False}
    print(json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2))
    return summary
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
