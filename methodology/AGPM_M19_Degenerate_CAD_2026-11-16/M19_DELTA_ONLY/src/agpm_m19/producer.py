"""M19 candidate generator. Never trusted as a certificate checker.

Allows generically repeated quadratic fibers and generic pairwise shared
linear roots. The base/special fiber is still exhaustively checked by the
upstream M18 vertical lifting engine; candidate proof is rederived elsewhere.
"""
from __future__ import annotations
import hashlib
from fractions import Fraction as Q
from itertools import combinations
from agpm_m18 import engine as e, algebra as a, _m16_checker_ref as m
from agpm_m18.producer_free_json import canonical

SCHEMA='agpm-m19-degenerate-quadratic-cad-receipt-v1'
METHOD='SUBRESULTANT_STRATIFIED_QUADRATIC_VERTICAL_CAD_V1'
GUARDS={
 'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
 'general_cad':False,'general_quantifier_elimination':False,
 'arbitrary_y_degree':False,'all_degeneracies_solved':False,
 'falsification_sampling_is_proof':False,'new_math_axioms':False
}

def dense(p):return m.dense(p)

def zero(p):return not p

def proportional(p,q):
    return all(not m.sub(m.mult(p[i],q[j]),m.mult(q[i],p[j]))
               for i in range(3) for j in range(i+1,3))

def null_disc(p):
    b,aa,c=p
    return not m.sub(m.mult(aa,aa),m.scale(m.mult(c,b),Q(4)))

def shared_type(p,q):
    dp=e.generic_degree(p);dq=e.generic_degree(q)
    if proportional(p,q):
        return 'GENERIC_PROPORTIONAL',None,None
    if dp==2 and dq==2:
        u=m.sub(m.mult(q[2],p[1]),m.mult(p[2],q[1]))
        v=m.sub(m.mult(q[2],p[0]),m.mult(p[2],q[0]))
        if not u:raise a.Incomplete('ZERO_PRINCIPAL_SUBRESULTANT_WITH_NONPROPORTIONAL_PAIR')
        return 'QUADRATIC_SHARED_LINEAR',v,u
    if dp==1 and dq==2:return 'LINEAR_QUADRATIC_SHARED',p[0],p[1]
    if dp==2 and dq==1:return 'QUADRATIC_LINEAR_SHARED',q[0],q[1]
    if dp==1 and dq==1:raise a.Incomplete('INCONSISTENT_LINEAR_COMMON_FACTOR')
    raise a.Incomplete('UNSUPPORTED_GENERIC_SHARED_PAIR')

def vanishes_on_linear(poly,v,u):
    b,aa,c=poly
    return not m.add(m.sub(m.mult(b,m.mult(u,u)),m.mult(aa,m.mult(v,u))),
                     m.mult(c,m.mult(v,v)))

def projection(extras):
    """Create discriminant/resultant/subresultant stratification with identities.

    All nonzero x-polynomial roots are projected. A zero discriminant is an
    exact repeated-factor identity; a zero resultant is analyzed using 2x2
    minors / degree<=2 subresultant instead of silently omitting it.
    """
    candidates=[];repeats=[];shared=[]
    for i,p in enumerate(extras):
        candidates.extend(v for v in p if m.degree(v)>0)
        if e.generic_degree(p)!=2:continue
        b,aa,c=p
        disc=m.sub(m.mult(aa,aa),m.scale(m.mult(b,c),Q(4)))
        if disc:
            candidates.append(disc)
        else:
            # 4*c*P = (2*c*y + a)^2 for all x,y, verified coefficientwise.
            v=aa;u=m.scale(c,Q(2))
            if not u or m.sub(m.scale(m.mult(b,c),Q(4)),m.mult(aa,aa)):
                raise a.Incomplete('BAD_GENERIC_REPEATED_QUADRATIC_IDENTITY')
            repeats.append({'equation':i,'kind':'GENERIC_REPEATED_QUADRATIC',
                            'factor_v':dense(v),'factor_u':dense(u)})
    for i,j in combinations(range(len(extras)),2):
        p,q=extras[i],extras[j]
        if min(e.generic_degree(p),e.generic_degree(q))<1:continue
        res=a.resultant(p,q)
        if res:
            candidates.append(res)
            continue
        kind,v,u=shared_type(p,q)
        if kind!='GENERIC_PROPORTIONAL':
            if not u or not vanishes_on_linear(p,v,u) or not vanishes_on_linear(q,v,u):
                raise a.Incomplete('INVALID_SHARED_LINEAR_IDENTITY')
            candidates.extend((u,v))
        shared.append({'first':i,'second':j,'kind':kind,
                       'factor_v':dense(v) if v is not None else None,
                       'factor_u':dense(u) if u is not None else None})
    words={tuple(m.dense(m.monic(p))) for p in candidates if m.degree(p)>0}
    fs=sorted((m.from_dense_unbounded(w) for w in words),
              key=lambda p:(m.degree(p),tuple(dense(p))))
    if len(fs)>80 or sum(m.degree(p) for p in fs)>42:raise a.Incomplete('PROJECTION_BUDGET')
    product={0:Q(1)}
    for f in fs:product=m.mult(product,f)
    whole=m.sf(product)
    if m.degree(whole)>30:raise a.Incomplete('SQUAREFREE_PROJECTION_BUDGET')
    ledger={'repeated_discriminants':repeats,'shared_resultants':shared}
    return fs,whole,ledger

def produce(src):
    atoms,eqs,dx,dy=e.read_source(src)
    factors,p,ledger=projection(eqs)
    roots,B=a.isolate(p,width=Q(1,256))
    if len(roots)>16:raise a.Incomplete('M19_TOO_MANY_BASE_ROOTS')
    xrows=[];total=0
    for j in range(len(roots)+1):
        if j==0:x=-B-1
        elif j==len(roots):x=B+1
        else:x=(roots[j-1][1]+roots[j][0])/2
        row=e.lift(e.XPoint(p,None,x),eqs,dx,dy,src,'open_x')
        xrows.append(row);total+=len(row['cells'])
        if j<len(roots):
            row=e.lift(e.XPoint(p,roots[j],None),eqs,dx,dy,src,'algebraic_x_section',j)
            xrows.append(row);total+=len(row['cells'])
        if total>850:raise a.Incomplete('M19_TWO_DIMENSION_CELL_BUDGET')
    decisive=None
    for i,row in enumerate(xrows):
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=(decisive is not None) if src['quantifier']=='EXISTS' else decisive is None
    proof={'projection_factors':[dense(f) for f in factors],
           'critical_squarefree':dense(p),'root_bound':str(B),
           'x_root_intervals':[{'left':str(l),'right':str(r),'count':1} for l,r in roots],
           'degeneracy_ledger':ledger,'x_cells':xrows}
    return {'schema':SCHEMA,'source':src,
            'source_sha256':hashlib.sha256(canonical(src)).hexdigest(),
            'method':METHOD,'proof':proof,'result':{'quantifier':src['quantifier'],
            'truth':bool(truth),'decisive_cell':decisive},'scope_guards':dict(GUARDS)}

def status(src):
    try:e.read_source(src)
    except (ValueError,TypeError,KeyError) as exc:
        return {'status':'REJECTED_SOURCE','reason':str(exc),'general_cad':False}
    try:return {'status':'CERTIFIED','receipt':produce(src)}
    except (a.Incomplete,ValueError,TypeError,KeyError,ArithmeticError,ZeroDivisionError,OverflowError,IndexError,RecursionError) as exc:
        return {'status':'UNKNOWN','reason':str(exc),'general_cad':False}
