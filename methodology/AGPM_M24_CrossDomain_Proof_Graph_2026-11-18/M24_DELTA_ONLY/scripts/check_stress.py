"""Deterministic falsification only. NOT a mathematical proof."""
from __future__ import annotations
import sys,copy,json,hashlib,random,math
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m24.independent_checker import verify
from agpm_m24.semantics import canonical
from agpm_m20 import algebra as a,source as s
from agpm_m23 import poly as p

def seal(z):
    z['graph_sha256']=hashlib.sha256(canonical({k:v for k,v in z.items() if k!='graph_sha256'})).hexdigest()
    return z

def calculate():
    dat=json.loads((ROOT/'evidence/M24_REFERENCE_GRAPHS.json').read_text('utf-8'))
    good=forged=points=0
    profiles={'forged_root':0,'fake_rule':0,'promoted_scope':0,'reversed_premise':0,'old_leaf':0}
    for row in dat['cases']:
        g=row['graph']; res=verify(g)
        if not res.accepted:raise ValueError('BASE_GRAPH_REJECTED:'+res.detail)
        good+=1
        modifications=[
          ('forged_root',lambda q:q['nodes'][4]['claim'].__setitem__('value',not q['nodes'][4]['claim']['value'])),
          ('fake_rule',lambda q:q['nodes'][2].__setitem__('rule','INVALID_HASH_ONLY_PROOF')),
          ('promoted_scope',lambda q:q['scope_guards'].__setitem__('general_cad',True)),
          ('reversed_premise',lambda q:q['nodes'][2].__setitem__('deps',['L23','L22'])),
          ('old_leaf',lambda q:q['nodes'][0]['receipt']['source'].__setitem__('quantifier','FORALL')),
        ]
        for key,fn in modifications:
            tampered=copy.deepcopy(g);fn(tampered);seal(tampered)
            if verify(tampered).accepted:raise ValueError('FALSE_ACCEPTANCE:'+key)
            forged+=1;profiles[key]+=1
        m22=g['nodes'][0]['receipt']['source'];m23=g['nodes'][1]['receipt']['source']
        polys,dx,dy=s.parse(m22)
        _,axes,_,_,_,zs=p.parse(m23)
        for i in range(6):
            x=dx[0]+(dx[1]-dx[0])*F(i,5)
            for j in range(5):
                y=dy[0]+(dy[1]-dy[0])*F(j,5)
                for t in (F(0),F(1,2),F(1)):
                    t22=s.signs_truth(m22,[a.sg(a.at(a.evaluate_y(poly,y),x)) for poly in polys])
                    t23=all(p.relation(p.evalpoly(A,(x,t))*y+p.evalpoly(B,(x,t)),op)
                            for A,B,op in zs)
                    if t22!=t23:raise ValueError('DIRECT_RATIONAL_SEMANTIC_MISMATCH')
                    points+=1
    return {'schema':'agpm-m24-finite-falsification-v1','certified_graphs':good,
            'forged_rehashed_graphs_rejected':forged,'forgery_profiles':profiles,
            'sampled_rational_points':points,'samples_are_not_proof':True,
            'general_cad':False}

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args()
    ret=calculate();path=ROOT/'evidence/M24_STRESS_FALSIFICATION.json'
    raw=json.dumps(ret,indent=2,ensure_ascii=False,sort_keys=True)+'\n'
    if args.write:path.write_text(raw,encoding='utf-8',newline='\n')
    elif not path.exists() or path.read_bytes()!=raw.encode('utf-8'):
        raise ValueError('STRESS_RECEIPT_NOT_DETERMINISTIC')
    print('M24_STRESS: PASS | valid='+str(ret['certified_graphs'])+
          ' | forged_rehashed_rejected='+str(ret['forged_rehashed_graphs_rejected'])+
          ' | sampled='+str(ret['sampled_rational_points'])+' | NOT_MATHEMATICAL_PROOF')
