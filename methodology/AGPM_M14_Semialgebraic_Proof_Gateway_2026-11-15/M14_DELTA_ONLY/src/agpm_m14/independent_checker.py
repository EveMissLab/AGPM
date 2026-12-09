"""Independent, exact-rational M14 certificate verifier.

No imports from producer.py or arith.py. Proof kernel for explicitly given
real polynomial preordering identities. NOT a decision procedure for all
semialgebraic problems; NOT a Lean/Coq formalization.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib
import json
import re

SRC='agpm-m14-semi-source-v1'
REC='agpm-m14-semi-proof-receipt-v1'
MODES={
 'GLOBAL_INCLUDED':'ALL_SOURCE_FEASIBLE_POINTS_PROJECT_INTO_TARGET',
 'GLOBAL_DISJOINT':'NO_SOURCE_FEASIBLE_POINT_PROJECTS_INTO_TARGET',
 'SOURCE_WITNESS':'EXPLICIT_RATIONAL_SOURCE_POINT_IN_TARGET',
 'INCLUSION_COUNTEREXAMPLE':'EXPLICIT_RATIONAL_SOURCE_POINT_OUTSIDE_TARGET'
}
GUARDS={
 'rh_proved':False, 'grh_proved':False, 'bsd_proved':False,
 'general_nonlinear_theorem':False, 'lean_coq_checked':False,
 'complete_quantifier_elimination':False
}

@dataclass(frozen=True)
class Result:
    accepted:bool
    verdict:str
    reason:str


def fields(o,names):
    if type(o) is not dict or set(o)!=set(names):
        raise ValueError('STRICT_FIELDS')


def frac(s):
    if type(s) is not str or not 1<=len(s)<=150:
        raise ValueError('RATIONAL_TYPE')
    try:
        x=Q(s)
    except (ValueError,ZeroDivisionError,TypeError):
        raise ValueError('RATIONAL_PARSE') from None
    if str(x)!=s or abs(x.numerator).bit_length()>192 or x.denominator.bit_length()>192:
        raise ValueError('NONCANONICAL_RATIONAL')
    return x


def norm(p):
    return {e:c for e,c in p.items() if c}


def poly(raw,n,degree_cap=6):
    if type(raw) is not list or len(raw)>40:
        raise ValueError('POLY_SHAPE')
    out={};last=None
    for term in raw:
        fields(term,('exp','coeff'))
        e=term['exp']
        if type(e) is not list or len(e)!=n or any(type(i) is not int or i<0 or i>6 for i in e):
            raise ValueError('EXP_SHAPE')
        if sum(e)>degree_cap:
            raise ValueError('SOURCE_DEGREE_CAP')
        ex=tuple(e)
        if last is not None and ex<=last:
            raise ValueError('DUPLICATE_UNSORTED_EXP')
        last=ex
        c=frac(term['coeff'])
        if not c:raise ValueError('ZERO_COEFF_NONCANONICAL')
        out[ex]=c
    return out


def budget(p):
    if len(p)>1800:raise ValueError('EXPANSION_TERM_LIMIT')
    for e,c in p.items():
        if sum(e)>24 or abs(c.numerator).bit_length()>1024 or c.denominator.bit_length()>1024:
            raise ValueError('EXPANSION_SIZE_LIMIT')
    return p


def con(c,n):
    return {(0,)*n:Q(c)} if c else {}


def plus(a,b):
    r=dict(a)
    for e,v in b.items():
        r[e]=r.get(e,Q(0))+v
        if not r[e]:del r[e]
    return budget(r)


def times(a,b):
    if not a or not b:return {}
    r={}
    for e,x in a.items():
        for f,y in b.items():
            g=tuple(i+j for i,j in zip(e,f))
            r[g]=r.get(g,Q(0))+x*y
            if not r[g]:del r[g]
        budget(r)
    return budget(r)


def power(a,k,n):
    if type(k) is not int or not 0<=k<=6:
        raise ValueError('POWER_LIMIT')
    r=con(1,n)
    for _ in range(k):r=times(r,a)
    return r


def substitution(f, images, n):
    r={}
    for ex,c in f.items():
        t=con(c,n)
        for idx,k in enumerate(ex):
            if k:t=times(t,power(images[idx],k,n))
        r=plus(r,t)
    return r


def evaluate(f,x):
    out=Q(0)
    for e,c in f.items():
        a=c
        for v,k in zip(x,e):a*=v**k
        out+=a
    return out


def sos(spec,n):
    if type(spec) is not list or not 1<=len(spec)<=8:
        raise ValueError('SOS_LIST_NONEMPTY')
    acc={}
    for sq in spec:
        fields(sq,('weight','poly'))
        w=frac(sq['weight'])
        if w<=0:raise ValueError('SOS_WEIGHT_NOT_POSITIVE')
        v=poly(sq['poly'],n,degree_cap=6)
        if not v:raise ValueError('SOS_ZERO_SQUARE')
        vv=times(v,v)
        acc=plus(acc,{ex:c*w for ex,c in vv.items()})
    return acc


def representation(terms, gs, n):
    if type(terms) is not list or len(terms)>24:
        raise ValueError('PREORDERING_LIST')
    seen=set();total={}
    for entry in terms:
        fields(entry,('subset','squares'))
        subset=entry['subset']
        if type(subset) is not list or any(type(i) is not int or not 0<=i<len(gs) for i in subset):
            raise ValueError('SUBSET_SHAPE')
        if subset!=sorted(set(subset)):
            raise ValueError('SUBSET_DUPLICATES')
        key=tuple(subset)
        if key in seen:raise ValueError('DUPLICATE_PREORDERING_SUBSET')
        seen.add(key)
        term=sos(entry['squares'],n)
        for i in subset:term=times(term,gs[i])
        total=plus(total,term)
    return total


def parse(source):
    fields(source,('schema','source_id','theory','scope','dimension','source_constraints','projection','target_constraints'))
    if source['schema']!=SRC or source['theory']!='REAL_SEMIALGEBRAIC' or source['scope']!='ALL_REAL_VECTORS':
        raise ValueError('SOURCE_SCOPE_OR_THEORY')
    ident=source['source_id']
    if type(ident) is not str or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,79}',ident,flags=re.ASCII):
        raise ValueError('SOURCE_ID')
    n=source['dimension']
    if type(n) is not int or not 1<=n<=3:
        raise ValueError('SOURCE_DIMENSION')
    sr=source['source_constraints']
    im=source['projection']
    tr=source['target_constraints']
    if type(sr) is not list or len(sr)>5 or type(im) is not list or not 1<=len(im)<=3 or type(tr) is not list or not 1<=len(tr)<=3:
        raise ValueError('CONSTRAINT_COUNTS')
    src=[poly(p,n,degree_cap=4) for p in sr]
    imgs=[poly(p,n,degree_cap=3) for p in im]
    tgt=[poly(p,len(im),degree_cap=4) for p in tr]
    pull=[substitution(f,imgs,n) for f in tgt]
    return n,src,imgs,tgt,pull


def point(raw,n):
    if type(raw) is not list or len(raw)!=n:
        raise ValueError('POINT_SHAPE')
    return [frac(s) for s in raw]


def check(source,receipt):
    try:
        n,src,imgs,tgt,pull=parse(source)
        fields(receipt,('schema','source_sha256','mode','claim','proof','scope_guards'))
        mode=receipt['mode']
        if receipt['schema']!=REC or type(mode) is not str or mode not in MODES or receipt['claim']!=MODES[mode]:
            raise ValueError('RECEIPT_CLAIM')
        g=receipt['scope_guards']
        if type(g) is not dict or set(g)!=set(GUARDS) or any(g[key] is not False for key in GUARDS):
            raise ValueError('SCOPE_GUARDS')
        source_sha=hashlib.sha256(json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()
        if receipt['source_sha256']!=source_sha:
            raise ValueError('SOURCE_SHA256')
        proof=receipt['proof']
        if type(proof) is not dict:raise ValueError('PROOF_TYPE')
        if mode=='GLOBAL_INCLUDED':
            fields(proof,('derivations',))
            xs=proof['derivations']
            if type(xs) is not list or len(xs)!=len(pull):
                raise ValueError('DERIVATION_COUNT')
            for goal,terms in zip(pull,xs):
                if representation(terms,src,n)!=goal:
                    raise ValueError('TARGET_PULLBACK_NOT_EQUAL_PREORDERING')
        elif mode=='GLOBAL_DISJOINT':
            fields(proof,('terms',))
            if representation(proof['terms'],src+pull,n)!=con(-1,n):
                raise ValueError('MINUS_ONE_PREORDERING_FAILED')
        elif mode in ('SOURCE_WITNESS','INCLUSION_COUNTEREXAMPLE'):
            fields(proof,('source_point',))
            x=point(proof['source_point'],n)
            if any(evaluate(p,x)<0 for p in src):
                raise ValueError('SOURCE_POINT_NOT_FEASIBLE')
            y=[evaluate(p,x) for p in imgs]
            target_vals=[evaluate(p,y) for p in tgt]
            if mode=='SOURCE_WITNESS' and any(v<0 for v in target_vals):
                raise ValueError('PROJECTED_WITNESS_NOT_IN_TARGET')
            if mode=='INCLUSION_COUNTEREXAMPLE' and not any(v<0 for v in target_vals):
                raise ValueError('NO_TARGET_VIOLATION')
        else:raise ValueError('UNSUPPORTED_MODE')
        return Result(True,'PASS_IN_DECLARED_REAL_SEMIALGEBRAIC_SCOPE','EXACT_RATIONAL_IDENTITY_OR_POINT_VERIFIED')
    except (TypeError,ValueError,KeyError,ArithmeticError,OverflowError,ZeroDivisionError,RecursionError,IndexError) as exc:
        return Result(False,'REJECTED',str(exc))
