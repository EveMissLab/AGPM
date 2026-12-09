"""Optional NON-proof deterministic workload profiling; reports real wall time.

Count and time baseline single-plan vs already-selected plan vs the TOTAL
cost of evaluating all admissible plans. No remote calls, no CI.
"""
from __future__ import annotations
import statistics,sys,time
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m10_tree import _calc_plan,_analyze
from eml_t2a.agpm.m5_search import LinearBound

def profile(repetitions=11):
    if type(repetitions) is not int or not 3<=repetitions<=30:
        raise ValueError('repetitions 3..30')
    rows=[]
    for a,b,rel in [((1,-1,-1,-1,-1),1,'lt'),((-1,1,1,-1,1),0,'le'),
                    ((-1,2,0,1,1),-1,'le'),((0,-2,1,1,-2),0,'le'),
                    ((1,-1,1,0,1),1,'lt')]:
        bound=LinearBound(tuple(F(x) for x in a),F(b),rel)
        rows.append((bound.coeffs,bound.bias,bound.relation))
    f=((F(0),F(1)),)*3;p='EEE';d=2
    reports,chosen,_=_analyze(rows,f,p,d)
    baseline=[0,1,2]
    assert chosen!=baseline
    def measure(fn):
        fn();ns=[]
        for _ in range(repetitions):
            start=time.perf_counter_ns();fn();ns.append(time.perf_counter_ns()-start)
        return statistics.median(ns)/1e6
    m_base=measure(lambda:_calc_plan(rows,f,p,baseline,d))
    m_opt=measure(lambda:_calc_plan(rows,f,p,chosen,d))
    m_select=measure(lambda:_analyze(rows,f,p,d))
    old=reports[0]['cost'];new=next(r['cost'] for r in reports if r['order']==chosen)
    print('Profiling uses local median wall milliseconds; single input; not general speedup')
    print('baseline ordered fibers:',baseline,'total_rows:',old['total_rows'],'median_ms:',round(m_base,4))
    print('selected ordered fibers:',chosen,'total_rows:',new['total_rows'],'median_ms:',round(m_opt,4))
    print('full plan-search inclusive median_ms:',round(m_select,4))
    print('improvement is certified ROW-COUNT REDUCTION only; end-to-end may be slower')
    return m_base,m_opt,m_select
if __name__=='__main__':profile(int(sys.argv[1]) if len(sys.argv)>1 else 11)
