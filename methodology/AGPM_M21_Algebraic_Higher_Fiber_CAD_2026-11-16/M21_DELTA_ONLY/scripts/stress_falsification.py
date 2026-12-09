"""Deterministic bounded stress, forged inverse reject, sample falsification only."""
from __future__ import annotations
import copy,hashlib,json,sys
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m21.producer import status
from agpm_m21.independent_checker import verify
from agpm_m20 import algebra as a,source as s
from build_reference import encoded

def fixture(i):
    d=(2,3,5,6,7,10)[i%6];k=i%5+1
    poly={'coeffs':[[str(-d),'0','1']],'relation':'='}
    cub={'coeffs':[[str(-k)],['0'],['0'],['1']],'relation':'='}
    y4={'coeffs':[['1'],['0'],['0'],['0'],['1']],'relation':'>='}
    repeated_y4={'coeffs':[['0'],['0'],['0'],['0'],['1']],'relation':'>='}
    atoms=[poly,cub] if i%2 else [poly,repeated_y4 if i%6==0 else y4]
    quant='FORALL' if i%7==0 else 'EXISTS'
    return {'schema':'agpm-m20-higher-fiber-source-v1','source_id':f'M21_STRESS_{i:03d}',
      'variables':['x','y'],'atoms':atoms,'formula':{'all':[{'atom':0},{'atom':1}]},
      'quantifier':quant,'domain':{'x':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
      'y':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}}}

def run():
    acc=fail=unknown=sampled=0
    for i in range(60):
        src=fixture(i);cand=status(src)
        if cand['status']!='CERTIFIED':unknown+=1;continue
        cert=cand['receipt'];assert verify(cert).accepted
        fake=copy.deepcopy(cert);fake['result']['truth']=not fake['result']['truth']
        if verify(fake).accepted:raise ValueError('FALSE_OPPOSITE_ACCEPTED')
        acc+=1;fail+=1
        polys,dx,dy=s.parse(src)
        # only falsification samples; all correctness rests on independent algebraic checker
        for x in (Q(-3),Q(-2),Q(-1),Q(0),Q(1),Q(2),Q(3)):
            for y in (Q(-2),Q(-1),Q(0),Q(1),Q(2)):
                sigs=[a.sg(a.at(a.by_at(p,x),y)) for p in polys]
                pred=s.signs_truth(src,sigs)
                if (cert['result']['truth'] is False and src['quantifier']=='EXISTS' and pred) or (cert['result']['truth'] is True and src['quantifier']=='FORALL' and not pred):
                    raise ValueError('SAMPLED_CONTRADICTION')
                sampled+=1
    return {'schema':'agpm-m21-stress-falsification-v1','seed':'DETERMINISTIC_D_LIST_2_3_5_6_7_10','sources':60,'accepted':acc,'unknown':unknown,'forged_opposite_rejected':fail,'sampled_rational_points':sampled,
     'not_a_mathematical_proof':True,'rh_proved':False,'general_cad':False}
if __name__=='__main__':
    obj=run();(ROOT/'evidence/M21_STRESS_FALSIFICATION.json').write_bytes(encoded(obj))
    print('M21_STRESS_GENERATED:',obj)
