"""Falsification-only stress: exact rational samples, no proof claim from sampling."""
from __future__ import annotations
from fractions import Fraction as Q
from pathlib import Path
import random,json,sys,copy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.producer import status
from agpm_m18.independent_checker import verify
from agpm_m18.engine import read_source,formula_value
from agpm_m18 import _m16_checker_ref as m
from agpm_m18.engine import read_source,projection


def random_source(rng,i):
    def nonzero_poly():
        k=rng.randint(0,1)
        a=[rng.randint(-3,3) for _ in range(k+1)]
        while len(a)>1 and a[-1]==0:a.pop()
        return [str(z) for z in a]
    count=rng.choice((1,1,1,2))
    atoms=[]
    for _ in range(count):
        b=nonzero_poly();aa=nonzero_poly()
        c=[str(rng.choice((0,1,2,-1,-2)))]
        if rng.randrange(13)==0:c=[str(rng.choice((-1,1))),str(rng.choice((-1,1)))]
        atoms.append({'b':b,'a':aa,'c':c,'relation':rng.choice(['<','<=','>','>=','=','!='])})
    formula={'atom':0} if count==1 else {'all' if rng.randrange(2) else 'any':[{'atom':j} for j in range(count)]}
    def domain():
        n=rng.randrange(4)
        if n==0:return {'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}
        if n==1:return {'lower':'-2','upper':'2','lower_closed':True,'upper_closed':False}
        if n==2:return {'lower':'0','upper':None,'lower_closed':rng.choice([False,True]),'upper_closed':False}
        return {'lower':'-1','upper':'1','lower_closed':rng.choice([False,True]),'upper_closed':rng.choice([False,True])}
    return {'schema':'agpm-m18-quadratic-fiber-source-v1','source_id':'RANDOM_'+str(i),'variables':['x','y'],
       'domain':{'x':domain(),'y':domain()},'atoms':atoms,'formula':formula,'quantifier':rng.choice(['EXISTS','FORALL'])}


def sample_domain(t,d):
    lo=d['lower'];hi=d['upper']
    if lo is not None and not (t>=Q(lo) if d['lower_closed'] else t>Q(lo)):return False
    if hi is not None and not (t<=Q(hi) if d['upper_closed'] else t<Q(hi)):return False
    return True


def check_grid(source,result):
    """Falsification only; 2D test points are never claimed complete."""
    grid=[Q(-4),Q(-3),Q(-2),Q(-3,2),Q(-1),Q(-1,2),Q(0),Q(1,2),Q(1),Q(3,2),Q(2),Q(3),Q(4)]
    valid=0
    for x in grid:
      if not sample_domain(x,source['domain']['x']):continue
      for y in grid:
        if not sample_domain(y,source['domain']['y']):continue
        signs=[]
        for atom in source['atoms']:
            def val(coeff):return sum(Q(v)*x**j for j,v in enumerate(coeff))
            signs.append(m.signed(val(atom['b'])+val(atom['a'])*y+val(atom['c'])*y*y))
        truth=formula_value(source['formula'],signs,source['atoms'])
        if (source['quantifier']=='FORALL' and result and not truth) or (source['quantifier']=='EXISTS' and not result and truth):
            raise ValueError('GRID_FALSIFIES_CERTIFICATE')
        valid+=1
    return valid


def run(count=45):
    rng=random.Random(20261116)
    accepted=unknown=budget_skipped=true_results=negative_flip_rejected=gridtested=0
    for i in range(count):
        src=random_source(rng,i)
        try:
            _,extras,_,_=read_source(src)
            _,p=projection(extras)
            if m.degree(p)>5:
                budget_skipped+=1;continue
        except ValueError:
            unknown+=1;continue
        res=status(src)
        if res['status']=='UNKNOWN':unknown+=1;continue
        receipt=res['receipt']
        if not verify(receipt).accepted:raise ValueError('M18_STRESS_INDEPENDENT_REJECT')
        accepted+=1
        true_results+=bool(receipt['result']['truth'])
        altered=copy.deepcopy(receipt)
        altered['result']['truth']=not altered['result']['truth']
        if verify(altered).accepted:raise ValueError('FORGED_OPPOSITE_ACCEPTED')
        negative_flip_rejected+=1
        gridtested+=check_grid(src,receipt['result']['truth'])
    report={'schema':'agpm-m18-stress-falsification-v1','seed':20261116,'total_sources':count,
       'certified':accepted,'unknown':unknown,'budget_skipped':budget_skipped,'true_certificates':true_results,
       'forged_opposite_rejected':negative_flip_rejected,'rational_points_checked':gridtested,
       'kind':'FALSIFICATION_ONLY_NOT_A_PROOF','rh_proved':False,'general_cad':False}
    (ROOT/'evidence/M18_STRESS_FALSIFICATION.json').write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print('M18_STRESS: PASS | '+json.dumps(report,sort_keys=True))
    return report

if __name__=='__main__':run()
