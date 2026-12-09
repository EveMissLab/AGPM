"""Deterministic falsification only. Sampling never establishes CAD correctness."""
from __future__ import annotations
import random,sys,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from agpm_m18 import engine as e, _m16_checker_ref as m
from agpm_m19 import producer
from agpm_m19.independent_checker import verify
from agpm_m18.producer_free_json import canonical
from generate_fixtures import source, line, times, X, O, C, minus, add, scaled

def sampled_truth(src,x,y,atoms,dx,dy):
    if not m.contains(x,dx) or not m.contains(y,dy):return None
    signs=[m.signed(sum((m.poly_at(p,x)*(y**k) for k,p in enumerate(pol)),F(0))) for pol in atoms]
    return e.formula_value(src['formula'],signs,src['atoms'])

def compute():
    rng=random.Random(20261116)
    samples=0;accepted=0;rejected_opposite=0;unresolved=0
    reasons={};index=[]
    for z in range(45):
        c=rng.randint(-2,2);k=rng.choice((-1,0,1))
        shared=line(add(minus(C(c)),minus(m.scale(X,F(k)))))
        left=line(minus(C(rng.randint(-2,2))))
        right=line(minus(C(rng.randint(-2,2))))
        p=times(shared,left);q=times(shared,right)
        # Alternate repeated, shared, scalar-proportional and nullification cases.
        if z%5==0:q=times(shared,shared)
        if z%7==0:p=scaled(p,add(X,C(1)))
        rel=rng.choice(('=','>=','<=','!='))
        rel2=rng.choice(('=','>=','<=','!='))
        quant=rng.choice(('EXISTS','FORALL'))
        src=source('STRESS_%02d'%z,[p,q],[rel,rel2],mode=quant)
        ans=producer.status(src)
        if ans['status']!='CERTIFIED':
            unresolved+=1;reasons[ans.get('reason','OTHER')]=reasons.get(ans.get('reason','OTHER'),0)+1
            continue
        rec=ans['receipt'];v=verify(rec)
        atoms,extras,dx,dy=e.read_source(src)
        if not v.accepted:raise ValueError('VALID_CERT_REJECTED:'+str(v))
        accepted+=1
        flip=copy.deepcopy(rec);flip['result']['truth']=not flip['result']['truth']
        if verify(flip).accepted:raise ValueError('FORGED_OPPOSITE_ACCEPTED')
        rejected_opposite+=1
        for i in range(-5,6):
            for j in range(-5,6):
                x=F(i,2);y=F(j,2)
                val=sampled_truth(src,x,y,atoms,dx,dy)
                if val is None:continue
                samples+=1
                if quant=='EXISTS' and not rec['result']['truth'] and val:
                    raise ValueError('EXISTENCE_FALSE_POSITIVE_FALSIFIED')
                if quant=='FORALL' and rec['result']['truth'] and not val:
                    raise ValueError('UNIVERSAL_TRUE_FALSE_POSITIVE_FALSIFIED')
        index.append({'source_id':src['source_id'],'truth':rec['result']['truth'],'quantifier':quant,
                      'base_roots':len(rec['proof']['x_root_intervals'])})
    return {'schema':'agpm-m19-falsification-only-v1','random_seed':20261116,
       'sources':45,'accepted':accepted,'unresolved':unresolved,'unresolved_reasons':reasons,
       'forged_opposite_rejected':rejected_opposite,'rational_points_scanned':samples,
       'certified_index':index,'trust_scope':'FALSIFICATION_ONLY_NOT_PROOF_OF_CAD',
       'general_cad':False,'rh_proved':False,'lean_checked':False}
if __name__=='__main__':
    out=compute()
    (ROOT/'evidence/M19_STRESS_FALSIFICATION.json').write_bytes(canonical(out))
    print('M19_STRESS_FALSIFICATION: PASS | sources=45 | accepted=',out['accepted'],'| UNKNOWN=',out['unresolved'], '| grid=',out['rational_points_scanned'],'| NOT_PROOF')
