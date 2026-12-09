"""Deterministic pointwise falsification only; never a global proof."""
from __future__ import annotations
import sys,random,copy,hashlib,json,math
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from agpm_m23 import poly as p,producer as g,independent_checker as chk
EVIDENCE=ROOT/'evidence/M23_STRESS_FALSIFICATION.json'


def independent_exists(source,vals):
    n,_,_,(zl,zu),bs,zs=p.parse(source)
    if not all(p.relation(p.evalpoly(f,vals),op) for f,op in bs):return False
    lower=[(zl,False)];upper=[(zu,True)]
    for a,b,op in zs:
        av=p.evalpoly(a,vals);bv=p.evalpoly(b,vals)
        if av==0:
            if not p.relation(bv,op):return False
        elif av>0:upper.append((-bv/av,op=='lt'))
        else:lower.append((-bv/av,op=='lt'))
    return all(lo<hi or (lo==hi and not (sl or su)) for lo,sl in lower for hi,su in upper)


def eval_formula(clauses,n,vals):
    for group in clauses:
        valid=True
        for t in group['tests']:
            v=p.evalpoly(p.parsepoly(t['poly'],n,False),vals)
            op=t['rel']
            z= v<0 if op=='<' else v<=0 if op=='<=' else v>0 if op=='>' else v>=0 if op=='>=' else v==0
            if not z:valid=False;break
        if valid:return True
    return False


def generate():
    rnd=random.Random(20261116);samples=0;forged=0;source_count=0;case_digests=[]
    for k in range(120):
        n=2+(k%2)
        zero=(0,)*n;axes=[['-1','1'] for _ in range(n)];grid=[['-1','0','1'] for _ in range(n)]
        z_atoms=[]
        for j in range(k%3+1):
            av={};bv={}
            for i in range(n):
                exp=tuple(1 if ii==i else 0 for ii in range(n))
                aa=rnd.randint(-2,2);bb=rnd.randint(-2,2)
                if aa:av[exp]=F(aa)
                if bb:bv[exp]=F(bb)
            ac=rnd.randint(-2,2);bc=rnd.randint(-3,3)
            if ac:av[zero]=F(ac)
            if bc:bv[zero]=F(bc)
            z_atoms.append({'a':p.enc(av),'b':p.enc(bv),'op':'lt' if rnd.randrange(2) else 'le'})
        src={'schema':p.SCHEMA,'source_id':f'STRESS_{k:04d}',
             'base_axes':axes,'grid_axes':grid,'z_interval':['-2','2'],
             'base_atoms':[],'z_atoms':z_atoms}
        branches=g.projected(src); source_count+=1
        for j in range(24):
            vals=tuple(F(rnd.randint(-8,8),8) for _ in range(n))
            if independent_exists(src,vals)!=eval_formula(branches,n,vals):
                raise ValueError(f'FALSIFIED_PARAMETRIC_PROJECTION_SOURCE_{k}_{j}')
            samples+=1
        if k<16:
            rr=g.make(src,'PROJECT');rr2=copy.deepcopy(rr)
            rr2['result']['truth']=False
            if not chk.verify(rr).accepted or chk.verify(rr2).accepted:raise ValueError('FORGED_PROJECT_PROOF_ACCEPTED')
            forged+=1
        case_digests.append(p.sha(src))
    return {'schema':'agpm-m23-deterministic-falsification-v1','seed':20261116,
            'generated_sources':source_count,'rational_base_points':samples,'tampered_proof_rejections':forged,
            'source_digest':hashlib.sha256(p.encoded(case_digests)).hexdigest(),
            'research_status':'FALSIFICATION_ONLY_NOT_PROOF','general_cad':False,'global_sampling_proof':False}


def run(check=False):
    doc=generate();data=p.encoded(doc)
    if check:
        if not EVIDENCE.is_file() or EVIDENCE.read_bytes()!=data:raise ValueError('STRESS_RECEIPT_CHANGED')
    else:EVIDENCE.write_bytes(data)
    print(f"M23_STRESS: PASS | sources={doc['generated_sources']} | sampled={doc['rational_base_points']} | forged_rejected={doc['tampered_proof_rejections']} | NOT_MATHEMATICAL_PROOF")

if __name__=='__main__':run('--check' in sys.argv)
