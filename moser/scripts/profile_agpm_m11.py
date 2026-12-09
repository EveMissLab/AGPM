"""OPTIONAL local profile: one synthetic fixed instance; never a proof or SLA."""
from __future__ import annotations
import json,statistics,sys,time
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m11_planner import make_m11_certificate
from eml_t2a.agpm.m11_checker import verify_m11_certificate
from eml_t2a.agpm.m10_tree import make_m10_certificate
from eml_t2a.agpm.m10_checker import verify_m10_certificate

C=lambda a,b=0,r='le':LinearBound(tuple(F(z) for z in a),F(b),r)
constraints=(C((1,-1,-1,-1,-1),1,'lt'),C((-1,1,1,-1,1)),C((-1,2,0,1,1),-1),
             C((0,-2,1,1,-2)),C((1,-1,1,0,1),1,'lt'))
BASE=((F(1),F(2)),)*2;IV=(F(0),F(1));FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)

def run(n=7):
    if not 3<=n<=101:raise ValueError('repetitions must be 3..101')
    params=dict(base_axes=BASE,fiber_intervals=(IV,)*3,cells=CELL,
                constraints=constraints,prefix='EEE',mode='PROJECT')
    fn={
        'direct_produce':lambda:make_m11_certificate(FORM,**params,policy='DIRECT'),
        'budget_produce':lambda:make_m11_certificate(FORM,**params,probe_limit=4,reuse_horizon=16),
        'm10_exhaustive_produce':lambda:make_m10_certificate(FORM,**params),
    }
    # Warm each path, do not benchmark certificate generation versus checking ambiguously.
    for f in fn.values():f()
    results={}
    for label,f in fn.items():
        readings=[]
        for _ in range(n):
            before=time.perf_counter_ns();obj=f();readings.append(time.perf_counter_ns()-before)
        ok=verify_m10_certificate(obj) if label.startswith('m10') else verify_m11_certificate(obj)
        if not ok.accepted:raise AssertionError(ok)
        results[label]={'median_ns':int(statistics.median(readings)),
                        'min_ns':min(readings),'max_ns':max(readings)}
    report={'status':'EXPLORATORY_SINGLE_PROCESS_SYNTHETIC_INPUT_NOT_PORTABLE',
            'observations':results,'repetitions':n,
            'no_global_optimality':True,'no_end_to_end_speedup_claim':True,
            'excluded_costs':['proof checker time','disk IO','other task families','source encoding']}
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return report
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 7)
