"""Reproducible bounded adversarial point-sampling; NEVER proof of CAD."""
from pathlib import Path
import random,sys,copy
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import algebra as a,source as s
from agpm_m20.producer import status
from agpm_m20.independent_checker import verify

def build(seed=20261116,n=60):
    rng=random.Random(seed)
    counts={'accepted':0,'unknown':0,'opposite_rejected':0,'sampled':0,'falsifications':0}
    for i in range(n):
        d=rng.choice((3,4));offset=rng.choice((-3,-2,-1,1,2,3))
        slope=rng.choice((-1,0,1))
        mode=rng.choice(('EXISTS','FORALL'))
        relation=rng.choice(('=','<','<=','>','>='))
        lower=rng.choice((None,'-1','0'))
        upper=rng.choice((None,'1','2'))
        if lower is not None and upper is not None and Q(lower)>=Q(upper):upper=None
        atom={'coeffs':[[str(offset),str(slope)]] + [['0']]*(d-1) + [['1']], 'relation':relation}
        source={'schema':'agpm-m20-higher-fiber-source-v1','source_id':'STRESS_'+str(i),
          'variables':['x','y'],'atoms':[atom],'formula':{'atom':0},'quantifier':mode,
          'domain':{
           'x':{'lower':lower,'upper':upper,'lower_closed':lower is not None,'upper_closed':False},
           'y':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}}}
        r=status(source)
        if r['status']=='UNKNOWN':counts['unknown']+=1;continue
        if r['status']!='CERTIFIED':raise ValueError('STRESS_INVALID_SOURCE')
        rec=r['receipt'];v=verify(rec)
        if not v.accepted:raise ValueError('STRESS_CERT_REJECTED '+v.detail)
        counts['accepted']+=1
        fake=copy.deepcopy(rec);fake['result']['truth']=not fake['result']['truth']
        if not verify(fake).accepted:counts['opposite_rejected']+=1
        for x in map(Q,(-2,-1,0,1,2)):
            for y in map(Q,(-2,-1,0,1,2)):
                if not s.contains(x,s.interval(source['domain']['x'])):continue
                signs=[a.sg(a.at(a.by_at(a.normalize_bivar(atom['coeffs']),x),y))]
                holds=s.signs_truth(source,signs);counts['sampled']+=1
                if mode=='EXISTS' and holds and not rec['result']['truth']:counts['falsifications']+=1
                if mode=='FORALL' and not holds and rec['result']['truth']:counts['falsifications']+=1
    if counts['falsifications'] or counts['opposite_rejected']!=counts['accepted']:raise ValueError('STRESS_FALSIFICATION_FOUND')
    return {'schema':'agpm-m20-stress-falsification-v1','seed':seed,'sources':n,**counts,
            'status':'FALSIFICATION_ONLY_NOT_MATHEMATICAL_PROOF'}

if __name__=='__main__':
    r=build()
    if '--write' in sys.argv:
        (ROOT/'evidence/M20_STRESS_FALSIFICATION.json').write_bytes(a.canonical(r))
    print('M20_STRESS: PASS |',r)
