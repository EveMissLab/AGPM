"""Separately rederive the M14->M15 unary transformation; no producer import."""
from __future__ import annotations
import hashlib,json
from fractions import Fraction as Q
from .independent_checker import verify,poly_add,poly_mult,extract,fraction,Verification


def parse_term(poly):
    if type(poly) is not list or len(poly)>40:raise ValueError('M14_TERM_COUNT')
    out={};last=-1
    for term in poly:
        if type(term) is not dict or set(term)!={'exp','coeff'}:raise ValueError('M14_TERM_FIELDS')
        xp=term['exp']
        if type(xp) is not list or len(xp)!=1 or type(xp[0]) is not int or not 0<=xp[0]<=12 or xp[0]<=last:raise ValueError('M14_NONCANONICAL_DEGREES')
        last=xp[0];v=fraction(term['coeff'])
        if v==0:raise ValueError('M14_NONCANONICAL_ZERO')
        out[xp[0]]=v
    return out


def subst(poly,f):
    out={}
    for j in range(max(poly,default=0),-1,-1):out=poly_add(poly_mult(out,f),({0:poly[j]} if j in poly else {}))
    return out


def canon_poly(p):return [str(p.get(k,Q(0))) for k in range(max(p,default=0)+1)]


def derive(m14):
    if type(m14) is not dict or set(m14)!={'schema','source_id','theory','scope','dimension','source_constraints','projection','target_constraints'}:raise ValueError('M14_FIELDS')
    if (m14['schema'],m14['theory'],m14['scope'])!=('agpm-m14-semi-source-v1','REAL_SEMIALGEBRAIC','ALL_REAL_VECTORS') or type(m14['dimension']) is not int or m14['dimension']!=1:raise ValueError('M14_SCOPE')
    name=m14['source_id']
    if type(name) is not str or not name.isascii() or not name.replace('_','').isalnum() or not 1<=len(name)<=59:raise ValueError('M14_NAME')
    proj=m14['projection'];g=m14['source_constraints'];h=m14['target_constraints']
    if type(proj) is not list or len(proj)!=1 or type(g) is not list or type(h) is not list or len(h)<1 or len(g)+len(h)>4:raise ValueError('M14_OUT_OF_SCOPE')
    f=parse_term(proj[0])
    if max(f,default=0)>3:raise ValueError('M14_PROJECTION_DEGREE')
    p=[parse_term(z) for z in g]
    q=[subst(parse_term(z),f) for z in h]
    if any(max(x,default=0)>6 for x in p+q):raise ValueError('M14_COMPOSITION_UNSUPPORTED')
    atoms=[{'coeffs':canon_poly(a),'relation':'>='} for a in p+q]
    incoming={'all':[{'atom':i} for i in range(len(p))]} if p else None
    outgoing={'all':[{'atom':i} for i in range(len(p),len(atoms))]}
    expr={'any':[{'not':incoming},outgoing]} if incoming else outgoing
    src={'schema':'agpm-m15-univariate-source-v1','source_id':'M14_'+name,'variable':'x',
         'domain':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},'atoms':atoms,
         'formula':expr,'quantifier':'FORALL'}
    extract(src)
    return src


def verify_bridge(bridge):
    try:
        if type(bridge) is not dict or set(bridge)!={'schema','m14_source','m14_source_sha256','m15_receipt','claim'}:raise ValueError('ADAPTER_KEYS')
        if bridge['schema']!='agpm-m15-m14-unary-adapter-v1' or bridge['claim']!='M14_ONE_VARIABLE_POLYNOMIAL_INCLUSION_DECIDED_AS_M15_FORALL':raise ValueError('ADAPTER_CLAIM')
        raw=(json.dumps(bridge['m14_source'],ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
        if bridge['m14_source_sha256']!=hashlib.sha256(raw).hexdigest():raise ValueError('M14_PROVENANCE')
        new=derive(bridge['m14_source'])
        if bridge['m15_receipt'].get('source')!=new:raise ValueError('M14_TO_M15_FORMULA_NOT_EQUIVALENT')
        result=verify(bridge['m15_receipt'])
        if not result.accepted:raise ValueError('M15_CERTIFICATE_NOT_VERIFIED: '+result.detail)
        return Verification(True,'ACCEPTED','M14_SOURCE_REPULLED_EXACTLY_AND_M15_PROOF_CHECKED')
    except (KeyError,TypeError,ValueError,ArithmeticError,OverflowError,ZeroDivisionError,RecursionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {e}')
