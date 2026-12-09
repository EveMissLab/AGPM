"""Untrusted bounded M22 certificate producer. Does not establish truth by itself."""
from __future__ import annotations
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, isqrt
import hashlib
from agpm_m20 import algebra as a,source as s,projection as proj,producer as p20
from agpm_m21 import producer as p21
from .field import RealAlgebraicField,choose_prime
from . import factors as fac

SCHEMA='agpm-m22-algebraic-factor-normalized-cad-v1'
METHOD='EXACT_FACTOR_WITNESS_MODPRIME_ALGEBRAIC_STURM_SUBRESULTANT'
GUARDS={'general_cad':False,'multivariate_qe':False,'rh_proved':False,'grh_proved':False,'bsd_proved':False,
        'lean_coq_checked':False,'numeric_sampling_is_proof':False,
        'arbitrary_generic_factorization':False,'all_algebraic_fields_supported':False}

class Unknown(Exception):pass


def _divisors(n):
    n=abs(n)
    if n>10**8:raise Unknown('RATIONAL_ROOT_ENUMERATION_INTEGER_BUDGET')
    if n==0:return [0]
    d=set()
    for i in range(1,isqrt(n)+1):
        if n%i==0:d.add(i);d.add(n//i)
    return sorted(d)


def rational_roots(p):
    p=a.trim(p);out=set()
    if a.degree(p)<1:return out
    if p[0]==0:
        out.add(Q(0));p=a.trim(p[1:])
    if a.degree(p)<1:return out
    # Clear denominators before using the rational root theorem!
    from .field import primitive_integer
    t=primitive_integer(p);nums=_divisors(t[0]);dens=_divisors(t[-1])
    if len(nums)*len(dens)>20000:raise Unknown('RATIONAL_ROOT_ENUMERATION_PAIR_BUDGET')
    for u in nums:
        for v in dens:
            if v==0:continue
            for sign in (-1,1):
                z=Q(sign*u,v)
                if a.at(p,z)==0:out.add(z)
    return out


def root_descriptors(critical,candidates):
    if a.degree(critical)<1:return []
    roots=a.isolate(critical,width=Q(1,512),maxroots=13)
    rationals=rational_roots(critical)
    result=[]
    for l,r in roots:
        matches=[z for z in rationals if l<z<r]
        if len(matches)>1:raise Unknown('RATIONAL_ISOLATION_COLLISION')
        if matches:
            result.append({'kind':'rational','value':str(matches[0]),'left':str(l),'right':str(r),'count':1})
            continue
        options=[]
        for q in candidates:
            if not 2<=a.degree(q)<=4:continue
            q=a.monic(q)
            if a.divmodp(critical,q)[1]!=a.ZERO or a.count(q,l,r)!=1:continue
            try:prime=choose_prime(q)
            except ValueError:continue
            options.append((a.degree(q),tuple(q),prime))
        if not options:raise Unknown('UNSUPPORTED_OR_NONMODULAR_ALGEBRAIC_BASE_ROOT')
        d,q,prime=min(options,key=lambda z:(z[0],z[1],z[2]))
        result.append({'kind':'algebraic','minpoly':a.enc(q),'mod_irred_prime':prime,
                       'left':str(l),'right':str(r),'count':1})
    return result


def rank_profile(field,vals):
    rows=[]
    for i,p in enumerate(vals):
        if field.deg(p)>0 and field.deg(field.deriv(p))>0:
            rows.append({'kind':'SELF_DERIVATIVE','first':i,'second':None,'gcd_degree':field.deg(field.gcd(p,field.deriv(p)))})
    for i,j in combinations(range(len(vals)),2):
        if min(field.deg(vals[i]),field.deg(vals[j]))>0:
            rows.append({'kind':'PAIR','first':i,'second':j,'gcd_degree':field.deg(field.gcd(vals[i],vals[j]))})
    return rows


def algebraic_row(src,polys,dx,dy,root):
    bracket=(a.rat(root['left']),a.rat(root['right']))
    field=RealAlgebraicField(a.read_poly(root['minpoly']),bracket,root['mod_irred_prime'])
    vals=[field.from_bivar(v) for v in polys]
    parts=[field.squarefree(v) for v in vals if field.deg(v)>0]
    for b in dy[:2]:
        if b is not None:parts.append((field.scalar(-b),field.one))
    whole=(field.one,)
    for z in parts:whole=field.pmul(whole,z)
    whole=field.squarefree(whole)
    if field.deg(whole)>16:raise Unknown('M22_TOTAL_VERTICAL_DEGREE_BUDGET')
    ivs=field.isolate(whole,width=Q(1,64),maxroots=16)
    B=field.bound(whole)
    xval=field.from_x((Q(0),Q(1)))
    def within_x():
        lo,hi,lc,uc=dx
        left=lo is None or (field.sign(field.sub(xval,field.scalar(lo)))>=0 if lc else field.sign(field.sub(xval,field.scalar(lo)))>0)
        right=hi is None or (field.sign(field.sub(field.scalar(hi),xval))>=0 if uc else field.sign(field.sub(field.scalar(hi),xval))>0)
        return left and right
    in_x=within_x()
    cells=[]
    for j in range(len(ivs)+1):
        y=-B-1 if j==0 else B+1 if j==len(ivs) else (ivs[j-1][1]+ivs[j][0])/2
        sigs=[field.sign(field.peval(v,y)) for v in vals]
        cells.append({'kind':'open_y','y_sample':str(y),'atom_signs':sigs,
          'in_domain':bool(in_x and s.contains(y,dy)),'formula_truth':s.signs_truth(src,sigs)})
        if j<len(ivs):
            iv=ivs[j];sigs=[field.root_sign(whole,v,iv) for v in vals]
            lo,hi,lc,uc=dy
            ltest=(field.scalar(-lo),field.one) if lo is not None else None
            htest=(field.scalar(hi),field.scalar(-1)) if hi is not None else None
            low=lo is None or (field.root_sign(whole,ltest,iv)>=0 if lc else field.root_sign(whole,ltest,iv)>0)
            high=hi is None or (field.root_sign(whole,htest,iv)>=0 if uc else field.root_sign(whole,htest,iv)>0)
            cells.append({'kind':'algebraic_y_root','root_index':j,'atom_signs':sigs,
               'in_domain':bool(in_x and low and high),'formula_truth':s.signs_truth(src,sigs)})
    return {'kind':'algebraic_critical_x','x_sample':None,
        'fiber_root_squarefree':field.encpoly(whole),'fiber_root_bound':str(B),
        'fiber_root_intervals':[{'left':str(l),'right':str(r),'count':1} for l,r in ivs],
        'fiber_rank_profile':rank_profile(field,vals),'cells':cells}


def normalize_route(src,hints):
    polys,dx,dy=s.parse(src)
    if hints is None:hints=fac.default_hints(polys)
    reduced=fac.witness(polys,hints)
    # Crucial: projection is computed over distinct squarefree factors,
    # not duplicated source equations whose generic resultant can vanish.
    factors,critical,ledger=proj.projection(reduced,dx,dy)
    roots=root_descriptors(critical,factors)
    total=0;rows=[]
    for k in range(len(roots)+1):
        x=Q(0) if not roots else a.rat(roots[0]['left'])-1 if k==0 else a.rat(roots[-1]['right'])+1 if k==len(roots) else (a.rat(roots[k-1]['right'])+a.rat(roots[k]['left']))/2
        row=p20.y_lift(src,polys,dx,dy,x,'open_x')
        rows.append(row);total+=len(row['cells'])
        if k<len(roots):
            r=roots[k]
            if r['kind']=='rational':row=p20.y_lift(src,polys,dx,dy,a.rat(r['value']),'rational_critical_x')
            else:row=algebraic_row(src,polys,dx,dy,r)
            rows.append(row);total+=len(row['cells'])
        if total>520:raise Unknown('M22_TOTAL_CELLS_BUDGET')
    decisive=None
    for i,row in enumerate(rows):
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    return {'schema':SCHEMA,'source':src,'source_sha256':hashlib.sha256(a.canonical(src)).hexdigest(),
        'route':'NORMALIZED_LIFT','proof':{'factor_witness':hints,'reduced_factors':[[a.enc(c) for c in p] for p in reduced],
        'projection_factors':[a.enc(v) for v in factors], 'critical_squarefree':a.enc(critical),
        'subresultant_chain':ledger,'critical_x_roots':roots,'x_cells':rows},
        'result':{'quantifier':src['quantifier'],'truth':bool(truth),'decisive_cell':decisive},
        'method':METHOD,'scope_guards':dict(GUARDS)}


def status(src,hints=None,prefer_new=False):
    try:s.parse(src)
    except (ValueError,TypeError,KeyError,IndexError) as e:
        return {'status':'REJECTED_SOURCE','reason':str(e)}
    if not prefer_new and hints is None:
        parent=p21.status(src)
        if parent['status']=='CERTIFIED':
            rec=parent['receipt']
            return {'status':'CERTIFIED','receipt':{'schema':SCHEMA,'source':src,
                'source_sha256':hashlib.sha256(a.canonical(src)).hexdigest(),
                'route':'M21_NATIVE','proof':{'m21_receipt':rec},'method':METHOD,
                'result':rec['result'],'scope_guards':dict(GUARDS)}}
    try:return {'status':'CERTIFIED','receipt':normalize_route(src,hints)}
    except (Unknown,s.Unresolved,ValueError,TypeError,ArithmeticError,OverflowError,IndexError,RecursionError,ZeroDivisionError) as e:
        return {'status':'UNKNOWN','reason':str(e),'general_cad':False}
