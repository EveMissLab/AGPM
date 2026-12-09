"""Falsification audit. Numeric rational samples are NOT mathematical proof."""
from __future__ import annotations
import sys,json,copy,random,hashlib
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m15 import producer as p15,independent_checker as c15
from agpm_m22 import producer as p22,independent_checker as c22
from agpm_m24.semantics import canonical
from agpm_m25.semantics import m15_to_m22
from agpm_m25.independent_checker import verify

def samples():
    rg=random.Random(20261118)
    n=75;checks=0
    for k in range(n):
        coeff=[str(rg.choice([-2,-1,0,1,2])),str(rg.choice([-2,-1,1,2]))]
        quan='EXISTS' if k%2 else 'FORALL'
        rel=['<=','<','>=','>','='][k%5]
        src={'schema':p15.SCHEMA,'source_id':f'M25_STRESS_{k:03d}',
             'variable':'x','domain':{'lower':'0','upper':'1','lower_closed':True,'upper_closed':True},
             'atoms':[{'coeffs':coeff,'relation':rel}],'formula':{'atom':0},'quantifier':quan}
        rec15=p15.produce(src)
        if not c15.verify(rec15).accepted:raise ValueError('M15_STRESS_REJECT')
        src22=m15_to_m22(src)
        st=p22.status(src22)
        if st['status']!='CERTIFIED' or not c22.verify(st['receipt']).accepted:
            raise ValueError('M22_STRESS_REJECT:'+str(st))
        if rec15['result']['truth'] is not st['receipt']['result']['truth']:
            raise ValueError('SEMANTIC_TRUTH_CONTRADICTION')
        a,b=map(Q,coeff)
        for j in range(16):
            x=Q(j,15);y=Q((j*7)%16,16)
            # a + b*x is independent of y by exact source translation.
            value=a+b*x
            atoms=src22['atoms']
            actual=Q(atoms[0]['coeffs'][0][0])+Q(atoms[0]['coeffs'][0][1])*x
            if value!=actual or not Q(0)<=y<Q(1):raise ValueError('FINITE_EMBEDDING_CONTRADICTION')
            checks+=1
    return n,checks

def forge():
    data=json.loads((ROOT/'evidence/M25_REFERENCE_GRAPHS.json').read_text('utf-8'))
    originals=[row['graph'] for row in data['cases'] if row['status']=='CERTIFIED']
    rejected=0
    for i in range(100):
        r=copy.deepcopy(originals[i%len(originals)])
        kind=i%9
        if kind==0:r['nodes'][0]['claim']['open_assumptions']=[]
        if kind==1:r['nodes'][1]['params']['m22_source' if False else 'target_source']['domain']['x']['upper']='2'
        if kind==2:r['nodes'][2]['receipt']['result']['truth']=not r['nodes'][2]['receipt']['result']['truth']
        if kind==3:r['nodes'][1]['claim']['formula']['value']=not r['nodes'][1]['claim']['formula']['value']
        if kind==4:r['root_claim']['open_assumptions']=[] if r['root_claim']['open_assumptions'] else ['H']
        if kind==5:r['nodes'][1]['rule']='M22_TO_M15'
        if kind==6:r['nodes'][0]['params']['value']=1
        if kind==7:r['nodes'][1]['params']['m15_source']['domain']['lower_closed']=False
        if kind==8:r['proof_status']='CLOSED' if r['proof_status']=='CONDITIONAL' else 'CONDITIONAL'
        tmp=dict(r);tmp.pop('graph_sha256')
        r['graph_sha256']=hashlib.sha256(canonical(tmp)).hexdigest()
        if verify(r).accepted:raise ValueError('FORGED_REHASHED_GRAPH_WAS_ACCEPTED:'+str(i))
        rejected+=1
    return rejected

def run(write=True):
    cases,points=samples();reject=forge()
    report={'schema':'agpm-m25-stress-falsification-v1','deterministic_sources':cases,
            'rational_x_y_points':points,'rehashed_forged_graphs_rejected':reject,
            'numeric_sampling_is_proof':False,'complete_multivariate_qe':False}
    if write:(ROOT/'evidence/M25_STRESS_FALSIFICATION.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')
    print(f'M25_STRESS: PASS | sources={cases} | rational_samples={points} | forged_rehashed_rejected={reject} | NOT_MATHEMATICAL_PROOF')
    return report
if __name__=='__main__':run()
