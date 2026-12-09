"""Bounded adversarial stress: finite samples are FALSIFICATION ONLY."""
from pathlib import Path
import sys,json,copy
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m22.producer import status
from agpm_m22.independent_checker import verify
from agpm_m20 import algebra as a,source as s

def mk(k):
    c=Q((k%9)-4,3)
    f=[a.enc((c,Q(-1))), ['0'],['1']]
    p=[a.enc(a.mul((c,Q(-1)),(c,Q(-1)))), ['0'],a.enc(a.scale((c,Q(-1)),Q(2))),['0'],['1']]
    rel='=' if k%3==0 else '<=' if k%3==1 else '>='
    quant='EXISTS' if k%2==0 else 'FORALL'
    src={'schema':s.SCHEMA,'source_id':'STRESS_'+str(k),'variables':['x','y'],
         'atoms':[{'coeffs':p,'relation':rel}],
         'formula':{'all':[{'atom':0}]},'quantifier':quant,
         'domain':{'x':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
                   'y':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}}}
    hints=[{'unit':'1','factors':[{'coeffs':f,'power':2}]}]
    return src,hints

def main():
    totals={'source_count':24,'accepted':0,'forged_opposite_rejected':0,'rational_samples':0,'sampled_contradictions':0,
            'trust_status':'NOT_MATHEMATICAL_PROOF'}
    for k in range(24):
        src,hints=mk(k)
        z=status(src,hints,prefer_new=True)
        if z['status']!='CERTIFIED':raise ValueError('STRESS_UNKNOWN')
        rec=z['receipt'];v=verify(rec)
        if not v.accepted:raise ValueError('STRESS_REJECTED: '+v.detail)
        totals['accepted']+=1
        fake=copy.deepcopy(rec);fake['result']['truth']=not fake['result']['truth']
        if not verify(fake).accepted:totals['forged_opposite_rejected']+=1
        ps,dx,dy=s.parse(src)
        for i in range(-3,4):
            for j in range(-3,4):
                x,y=Q(i,2),Q(j,2)
                sign=a.sg(a.at(a.by_at(ps[0],x),y))
                val=s.relation(sign,src['atoms'][0]['relation'])
                if (src['quantifier']=='EXISTS' and not rec['result']['truth'] and val) or (src['quantifier']=='FORALL' and rec['result']['truth'] and not val):
                    totals['sampled_contradictions']+=1
                totals['rational_samples']+=1
    if totals['sampled_contradictions'] or totals['accepted']!=24 or totals['forged_opposite_rejected']!=24:
        raise ValueError('STRESS_FALSIFICATION_FAILED')
    evidence=ROOT/'evidence/M22_STRESS_FALSIFICATION.json'
    expected={'schema':'agpm-m22-stress-falsification-v1','counts':totals}
    if evidence.exists() and json.loads(evidence.read_text('utf-8'))!=expected:raise ValueError('STRESS_RECEIPT_CHANGED')
    print('M22_STRESS: PASS | sources=24 | accepted=24 | forged_opposites_rejected=24 | sampled=1176 | NOT_MATHEMATICAL_PROOF')
    return expected
if __name__=='__main__':main()
