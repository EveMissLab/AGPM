"""Untrusted M21 candidate generator; never serves as a certificate checker."""
from __future__ import annotations
from fractions import Fraction as Q
import hashlib
from agpm_m20 import algebra as a,source as s,projection as proj,producer as p20
from .quad_field import Quadratic,ONE,ZERO,rational_square

SCHEMA='agpm-m21-quadratic-algebraic-base-higher-fiber-cad-receipt-v1'
METHOD='QUADRATIC_FIELD_STURM_HIGHER_FIBER_WITH_PINNED_M20_FALLBACK'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
'general_cad':False,'general_quantifier_elimination':False,'all_algebraic_base_degrees':False,
'generic_high_y_shared_factors':False,'all_degeneracies_solved':False,
'numeric_sampling_is_proof':False}

class Unknown(Exception):pass

def rational_candidates(l,r,p):
    from math import gcd
    for den in range(1,25):
        nlo=max(-16*den, (l.numerator*den)//l.denominator-1)
        nhi=min(16*den, (r.numerator*den)//r.denominator+2)
        for num in range(nlo,nhi+1):
            if gcd(abs(num),den)!=1:continue
            v=Q(num,den)
            if l<v<r and a.at(p,v)==0:return v
    return None

def select_roots(critical,factors):
    if a.count(critical)>12:raise Unknown('TOO_MANY_BASE_REAL_ROOTS')
    intervals=a.isolate(critical,width=Q(1,256),maxroots=12)
    out=[]
    for l,r in intervals:
        z=rational_candidates(l,r,critical)
        if z is not None:
            out.append({'kind':'rational','value':str(z),'left':str(l),'right':str(r)})
            continue
        candidates=[]
        for q in factors:
            if a.degree(q)!=2:continue
            q=a.monic(q); disc=q[1]**2-4*q[0]
            if disc<=0 or rational_square(disc):continue
            _,rem=a.divmodp(critical,q)
            if rem==a.ZERO and a.count(q,l,r)==1:candidates.append(q)
        if not candidates:raise Unknown('UNSUPPORTED_NONQUADRATIC_BASE_ALGEBRAIC_ROOT')
        q=sorted(candidates,key=lambda t:tuple(t))[0]
        out.append({'kind':'quadratic','minpoly':a.enc(q),'left':str(l),'right':str(r)})
    return out

def rank_profile(field,polys):
    out=[]
    for i,p in enumerate(polys):
        if field.degree(p)>0 and field.degree(field.deriv(p))>0:
            out.append({'kind':'SELF_DERIVATIVE','first':i,'second':None,'gcd_degree':field.degree(field.gcd(p,field.deriv(p)))})
    for i in range(len(polys)):
        for j in range(i+1,len(polys)):
            if field.degree(polys[i])>0 and field.degree(polys[j])>0:
                out.append({'kind':'PAIR','first':i,'second':j,'gcd_degree':field.degree(field.gcd(polys[i],polys[j]))})
    return out

def y_lift_algebraic(src,polys,dx,dy,root):
    bracket=(a.rat(root['left']),a.rat(root['right']))
    field=Quadratic(a.read_poly(root['minpoly']),bracket)
    vals=[field.from_source(v) for v in polys]
    factors=[field.squarefree(p) for p in vals if field.degree(p)>0]
    for bound in dy[:2]:
        if bound is not None:factors.append((field.rat(-bound),ONE))
    whole=(ONE,)
    for f in factors:whole=field.mulp(whole,f)
    whole=field.squarefree(whole)
    if field.degree(whole)>14:raise Unknown('VERTICAL_TOTAL_DEGREE_BUDGET')
    yroots=field.isolate(whole,width=Q(1,64),maxroots=14)
    B=field.bound(whole)
    def xin():
        l,u,lc,uc=dx
        below=l is None or (field.sign(field.sub(field.from_x_poly((Q(0),Q(1))),field.rat(l)))>=0 if lc else field.sign(field.sub(field.from_x_poly((Q(0),Q(1))),field.rat(l)))>0)
        above=u is None or (field.sign(field.sub(field.rat(u),field.from_x_poly((Q(0),Q(1)))))>=0 if uc else field.sign(field.sub(field.rat(u),field.from_x_poly((Q(0),Q(1)))))>0)
        return below and above
    in_x=xin()
    rows=[]
    for j in range(len(yroots)+1):
        if j==0:y=-B-Q(1)
        elif j==len(yroots):y=B+Q(1)
        else:y=(yroots[j-1][1]+yroots[j][0])/2
        sigs=[field.sign(field.at(v,y)) for v in vals]
        rows.append({'kind':'open_y','y_sample':str(y),'atom_signs':sigs,
             'in_domain':bool(in_x and s.contains(y,dy)),
             'formula_truth':s.signs_truth(src,sigs)})
        if j<len(yroots):
            iv=yroots[j];sigs=[field.root_sign(whole,v,iv) for v in vals]
            l,u,lc,uc=dy
            low=l is None or ((field.root_sign(whole,(field.rat(-l),ONE),iv)>=0) if lc else field.root_sign(whole,(field.rat(-l),ONE),iv)>0)
            hi=u is None or ((field.root_sign(whole,(field.rat(u),field.rat(-Q(1))),iv)>=0) if uc else field.root_sign(whole,(field.rat(u),field.rat(-Q(1))),iv)>0)
            rows.append({'kind':'algebraic_y_root','root_index':j,'atom_signs':sigs,
                 'in_domain':bool(in_x and low and hi),'formula_truth':s.signs_truth(src,sigs)})
    return {'kind':'quadratic_critical_x','x_sample':None,
            'fiber_root_squarefree':field.encode_poly(whole),
            'fiber_root_bound':str(B),
            'fiber_root_intervals':[{'left':str(l),'right':str(r),'count':1} for l,r in yroots],
            'fiber_rank_profile':rank_profile(field,vals),'cells':rows}

def produce_new(src):
    polys,dx,dy=s.parse(src)
    factors,critical,ledger=proj.projection(polys,dx,dy)
    roots=select_roots(critical,factors)
    if not any(r['kind']=='quadratic' for r in roots):raise Unknown('NO_NEW_ALGEBRAIC_BASE_TO_LIFT')
    rows=[];total=0
    for k in range(len(roots)+1):
        x=Q(0) if not roots else a.rat(roots[0]['left'])-Q(1) if k==0 else a.rat(roots[-1]['right'])+Q(1) if k==len(roots) else (a.rat(roots[k-1]['right'])+a.rat(roots[k]['left']))/2
        row=p20.y_lift(src,polys,dx,dy,x,'open_x');rows.append(row);total+=len(row['cells'])
        if k<len(roots):
            r=roots[k]
            if r['kind']=='rational':
                row=p20.y_lift(src,polys,dx,dy,a.rat(r['value']),'rational_critical_x')
            else:row=y_lift_algebraic(src,polys,dx,dy,r)
            rows.append(row);total+=len(row['cells'])
        if total>390:raise Unknown('M21_BIVARIATE_CELL_BUDGET')
    decisive=None
    for i,row in enumerate(rows):
        for j,v in enumerate(row['cells']):
            if v['in_domain'] and (v['formula_truth'] if src['quantifier']=='EXISTS' else not v['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    return {'schema':SCHEMA,'source':src,'source_sha256':hashlib.sha256(a.canonical(src)).hexdigest(),
        'method':METHOD,'route':'ALGEBRAIC_LIFT','proof':{'projection_factors':[a.enc(v) for v in factors],
          'critical_squarefree':a.enc(critical),'subresultant_ledger':ledger,'critical_x_roots':roots,
          'x_cells':rows},'result':{'quantifier':src['quantifier'],'truth':bool(truth),'decisive_cell':decisive},
        'scope_guards':dict(GUARDS)}

def status(src):
    m20=p20.status(src)
    if m20['status']=='REJECTED_SOURCE':return m20
    if m20['status']=='CERTIFIED':
        return {'status':'CERTIFIED','receipt':{'schema':SCHEMA,'source':src,'source_sha256':hashlib.sha256(a.canonical(src)).hexdigest(),
            'method':METHOD,'route':'M20_NATIVE','proof':{'m20_receipt':m20['receipt']},
            'result':m20['receipt']['result'],'scope_guards':dict(GUARDS)}}
    try:return {'status':'CERTIFIED','receipt':produce_new(src)}
    except (Unknown,s.Unresolved,ValueError,TypeError,ArithmeticError,OverflowError,IndexError,RecursionError,ZeroDivisionError) as exc:
        return {'status':'UNKNOWN','reason':str(exc),'general_cad':False}
