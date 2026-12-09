"""Deterministic bounded random falsification; NOT a mathematical proof oracle."""
from pathlib import Path
import random,json,sys,copy
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'M16_DELTA_ONLY'
sys.path.insert(0,str(D/'src'))
from agpm_m16 import producer as p,independent_checker as c
rng=random.Random(20261115)
D0={'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}
points=[Q(k,2) for k in range(-4,5)]
accepted=unknown=0;true=0;model_points=0;doubly_checked=0
for k in range(350):
    atoms=[]
    for i in range(2):
        a=rng.choice([['0'],['1'],['-1'],['0','1']])
        b=rng.choice([['0'],['1'],['-1'],['0','1'],['1','-1'],['-1','0','1'],['1','0','1'],['0','0','1']])
        atoms.append({'a':a,'b':b,'relation':rng.choice(['<','<=','=','!=','>','>='])})
    source={'schema':p.SCHEMA,'source_id':'STRESS_'+str(k),'variables':['x','y'],
            'domain':{'x':D0,'y':D0},'atoms':atoms,
            'formula':{'all':[{'atom':0},{'atom':1}]} if k%3 else {'any':[{'atom':0},{'not':{'atom':1}}]},
            'quantifier':rng.choice(['EXISTS','FORALL'])}
    try:rec=p.produce(source)
    except p.Unknown:
        unknown+=1;continue
    if not c.verify(rec).accepted:raise RuntimeError('INDEPENDENT_REJECTED_'+str(k))
    accepted+=1;true+=int(rec['result']['truth'])
    false=copy.deepcopy(rec);false['result']['truth']=not false['result']['truth']
    if c.verify(false).accepted:raise RuntimeError('FALSE_CLAIM_ACCEPTED_'+str(k))
    doubly_checked+=1
    for x in points:
        for y in points:
            sgn=[p.sign(p.polyval(aa,x)*y+p.polyval(bb,x)) for aa,bb in p.parse(source)[0]]
            b=p.bool_formula(source['formula'],sgn,source['atoms'])
            if source['quantifier']=='EXISTS' and rec['result']['truth'] is False and b:
                raise RuntimeError('FALSE_NO_WITNESS_'+str(k))
            if source['quantifier']=='FORALL' and rec['result']['truth'] is True and not b:
                raise RuntimeError('FALSE_ALL_TRUE_'+str(k))
            model_points+=1
report={'schema':'agpm-m16-deterministic-falsification-v1','random_seed':20261115,
        'sources':350,'accepted':accepted,'unknown':unknown,'true_results':true,
        'checker_acceptance_and_forged_opposite_rejection':doubly_checked,
        'rational_grid_points_tested':model_points,
        'trust_status':'FALSIFICATION_ONLY_NOT_PROOF_OF_CAD'}
raw=(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
path=D/'evidence/M16_RANDOM_STRESS.json'
if '--write-evidence' in sys.argv:
    path.write_bytes(raw)
elif path.read_bytes()!=raw:
    raise SystemExit('M16_RANDOM_STRESS: NONDETERMINISTIC_OR_TAMPERED_EVIDENCE')
print('M16_RANDOM_STRESS: PASS | '+str(report))
