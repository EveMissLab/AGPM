"""Audited, deliberately bounded source transformations for M25.

All transformations have explicit quantified semantics; neither provenance hashes
nor equality of variable names is taken to establish logical equivalence.
"""
from __future__ import annotations
import hashlib
import json
from fractions import Fraction as Q
from agpm_m15 import independent_checker as m15
from agpm_m13 import independent_checker as m13
from agpm_m20 import source as m20, algebra as a20
from agpm_m24.semantics import typed_equal, canonical


def source_hash15(src):
    m15.extract(src)
    raw=(json.dumps(src,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def source_hash22(src):
    m20.parse(src)
    return hashlib.sha256(a20.canonical(src)).hexdigest()


def literal(system,source_sha256,quantifier,value):
    if system not in ('M15','M22','M13') or quantifier not in ('EXISTS','FORALL') or type(value) is not bool:
        raise ValueError('LITERAL_TYPE')
    if system=='M13' and quantifier!='EXISTS':raise ValueError('M13_ONLY_EXISTENTIAL')
    if type(source_sha256) is not str or len(source_sha256)!=64 or any(c not in '0123456789abcdef' for c in source_sha256):
        raise ValueError('INVALID_SOURCE_HASH')
    return {'tag':'literal','system':system,'source_sha256':source_sha256,'quantifier':quantifier,'value':value}


def m15_to_m22(src):
    """M15 formula on x -> M22 on [a,b] x [0,1), y-independent.

    For nonempty y set, exists/forall over product equals the same x formula.
    Equality also holds at rational boundary points, since M15 x interval is
    identical including endpoint flags, and y is deliberately ignored.
    """
    ps,_,lo,hi=m15.extract(src)
    d=src['domain']
    if lo is None or hi is None or not (lo<hi and d['lower_closed'] and d['upper_closed']):
        raise ValueError('M15_TO_M22_REQUIRES_NONEMPTY_FINITE_CLOSED_X')
    if len(ps)>3 or any(m15.poly_degree(p)>2 for p in ps):
        raise ValueError('M15_TO_M22_DEGREE_OR_ATOM_CAP')
    atoms=[]
    for i,atom in enumerate(src['atoms']):
        coeff=[str(ps[i].get(j,Q(0))) for j in range(m15.poly_degree(ps[i])+1)] or ['0']
        atoms.append({'coeffs':[coeff],'relation':atom['relation']})
    out={'schema':m20.SCHEMA,'source_id':'X25_'+src['source_id'],
         'variables':['x','y'],'atoms':atoms,'formula':src['formula'],
         'quantifier':src['quantifier'],
         'domain':{'x':dict(src['domain']),
                   'y':{'lower':'0','upper':'1','lower_closed':True,'upper_closed':False}}}
    m20.parse(out)
    return out


def check_m15_m22(src15,src22):
    expected=m15_to_m22(src15)
    if not typed_equal(expected,src22):raise ValueError('M15_M22_SOURCE_TRANSLATION_MISMATCH')
    return True


def m15_to_m13(src):
    """M15 bounded closed x + <=/>= *ordered conjunction* -> M13 1D linear.

    Feasible affine source domain is identical to M15 x domain; M13 target
    constraints encode the ordered atom conjunction via identity projection.
    """
    ps,_,lo,hi=m15.extract(src)
    d=src['domain']
    if src['quantifier']!='EXISTS' or lo is None or hi is None or not(lo<hi and d['lower_closed'] and d['upper_closed']):
        raise ValueError('M13_BRIDGE_REQUIRES_BOUNDED_CLOSED_M15_EXISTS')
    if len(ps)>3 or any(m15.poly_degree(p)>1 for p in ps):raise ValueError('M13_BRIDGE_LINEAR_ATOMS_ONLY')
    if any(a['relation'] not in ('<=','>=') for a in src['atoms']):
        raise ValueError('M13_BRIDGE_NONSTRICT_CONJUNCTION_ONLY')
    form=src['formula']
    expected={'atom':0} if len(ps)==1 else {'all':[{'atom':i} for i in range(len(ps))]}
    if not typed_equal(form,expected):raise ValueError('M13_BRIDGE_ORDERED_ATOMS_ONLY')
    target=[]
    for a,p in zip(src['atoms'],ps):
        c=p.get(0,Q(0));b=p.get(1,Q(0))
        if a['relation']=='<=':target.append({'coeffs':[str(b)],'bound':str(-c)})
        else:target.append({'coeffs':[str(-b)],'bound':str(c)})
    res={'schema':m13.SOURCE_SCHEMA,'source_id':'AF25_'+src['source_id'],
         'theory':'REAL_AFFINE','dimension':1,'points':None,
         'constraints':[{'coeffs':['-1'],'bound':str(-lo)},{'coeffs':['1'],'bound':str(hi)}],
         'projection_chain':[{'name':'Identity','matrix':[['1']]}],
         'target':target,'scope':'ALL_REALS'}
    m13._parse_source(res)
    return res


def check_m15_m13(src15,src13):
    if not typed_equal(m15_to_m13(src15),src13):raise ValueError('M13_M15_SOURCE_TRANSLATION_MISMATCH')
    return True


def hash13(src):
    m13._parse_source(src)
    return hashlib.sha256(json.dumps(src,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()
