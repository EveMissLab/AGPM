"""Untrusted producer of bounded rational-base quartic-fiber CAD receipts."""
from __future__ import annotations
from fractions import Fraction as Q
import hashlib
from . import algebra as a,source as s,projection as proj
from .source import Unresolved
SCHEMA='agpm-m20-higher-fiber-subresultant-cad-receipt-v1'
METHOD='QX_SUBRESULTANT_RESULTANT_STURM_RATIONAL_BASE_HIGHER_Y_CAD'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'general_cad':False,'general_quantifier_elimination':False,
        'all_x_critical_algebraic_roots_supported':False,
        'generic_y_repeated_factors_solved':False,'all_generic_shared_factors_solved':False,
        'numeric_grid_is_proof':False}

def pairs(polys,x):
    values=[a.by_at(v,x) for v in polys]
    pairs=[]
    for kind,i,j,p,q in proj.make_pairs(polys):
        pp=values[i];qq=a.derivative(pp) if j is None else values[j]
        if a.degree(pp)>=1 and a.degree(qq)>=1:
            # full row rank profile of ordinary rational Sylvester matrix
            d=a.sylvester_special_rank(pp,qq)
            pairs.append({'kind':kind,'first':i,'second':j,'gcd_degree':d})
    return pairs

def y_lift(src,polys,dx,dy,x,kind):
    vals=[a.by_at(p,x) for p in polys]
    candidates=[a.squarefree(p) for p in vals if a.degree(p)>0]
    for bound in dy[:2]:
        if bound is not None:candidates.append((-bound,Q(1)))
    rootpoly=a.ONE
    for p in candidates:rootpoly=a.mul(rootpoly,p)
    rootpoly=a.squarefree(rootpoly)
    roots=a.isolate(rootpoly,width=Q(1,128),maxroots=20)
    if len(roots)>14:raise Unresolved('FIBER_ROOT_BUDGET')
    allrows=[]
    b=a.cauchy_bound(rootpoly)
    def mk(sigs,inside,y_kind,**others):
        return {'kind':y_kind,'atom_signs':sigs,'in_domain':bool(inside),
                'formula_truth':s.signs_truth(src,sigs),**others}
    for j in range(len(roots)+1):
        if j==0:y=-b-1
        elif j==len(roots):y=b+1
        else:y=(roots[j-1][1]+roots[j][0])/2
        sigs=[a.sg(a.at(p,y)) for p in vals]
        allrows.append(mk(sigs,s.contains(x,dx) and s.contains(y,dy),'open_y',y_sample=str(y)))
        if j<len(roots):
            iv=roots[j]
            sigs=[a.root_sign(rootpoly,p,iv) for p in vals]
            l,u,lc,uc=dy
            below= l is None or (a.root_sign(rootpoly,(-l,Q(1)),iv)>=0 if lc else a.root_sign(rootpoly,(-l,Q(1)),iv)>0)
            above= u is None or (a.root_sign(rootpoly,(u,-Q(1)),iv)>=0 if uc else a.root_sign(rootpoly,(u,-Q(1)),iv)>0)
            allrows.append(mk(sigs,s.contains(x,dx) and below and above,'algebraic_y_root',root_index=j))
    return {'kind':kind,'x_sample':str(x),'fiber_root_squarefree':a.enc(rootpoly),
            'fiber_root_intervals':[{'left':str(l),'right':str(r),'count':1} for l,r in roots],
            'fiber_rank_profile':pairs(polys,x),'cells':allrows}

def produce(src):
    polys,dx,dy=s.parse(src)
    fs,p,subres=proj.projection(polys,dx,dy)
    xs=proj.rational_critical_roots(p)
    rows=[];total=0
    for j in range(len(xs)+1):
        if not xs:x=Q(0)
        elif j==0:x=xs[0]-1
        elif j==len(xs):x=xs[-1]+1
        else:x=(xs[j-1]+xs[j])/2
        row=y_lift(src,polys,dx,dy,x,'open_x');rows.append(row);total+=len(row['cells'])
        if j<len(xs):
            row=y_lift(src,polys,dx,dy,xs[j],'rational_critical_x');rows.append(row);total+=len(row['cells'])
        if total>390:raise Unresolved('TWO_DIMENSION_CELL_BUDGET')
    decisive=None
    for i,row in enumerate(rows):
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    return {'schema':SCHEMA,'source':src,'source_sha256':hashlib.sha256(a.canonical(src)).hexdigest(),
            'method':METHOD,'proof':{'projection_factors':[a.enc(f) for f in fs],
             'critical_squarefree':a.enc(p),'subresultant_ledger':subres,
             'critical_x_roots':[str(x) for x in xs],'x_cells':rows},
            'result':{'quantifier':src['quantifier'],'truth':bool(truth),'decisive_cell':decisive},
            'scope_guards':dict(GUARDS)}

def status(src):
    try:s.parse(src)
    except (ValueError,TypeError,KeyError,IndexError) as ex:return {'status':'REJECTED_SOURCE','reason':str(ex)}
    try:return {'status':'CERTIFIED','receipt':produce(src)}
    except (Unresolved,ValueError,TypeError,ArithmeticError,IndexError,OverflowError,RecursionError) as ex:
        return {'status':'UNKNOWN','reason':str(ex),'general_cad':False}
