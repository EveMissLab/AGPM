"""UNTRUSTED M15 certificate candidate producer. Only rational arithmetic.

Produces a full real-line sign decomposition for rational univariate polynomial
formulas. A *separate* checker reconstructs all the mathematics independently.
"""
from __future__ import annotations
from fractions import Fraction as Q
import hashlib
import json

SCHEMA = 'agpm-m15-univariate-source-v1'
RECEIPT = 'agpm-m15-sturm-receipt-v1'
RELATIONS = {'<','<=','=','!=','>=','>'}
GUARDS = {'rh_proved':False,'grh_proved':False,'bsd_proved':False,
          'complete_multivariate_qe':False,'lean_coq_checked':False,
          'general_geometry_prover':False,'external_solver_trusted':False}


def canon(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False)+'\n').encode('utf-8')


def q(v):
    if type(v) is not str or len(v)>100:
        raise ValueError('FRACTION_MUST_BE_STRING')
    t=Q(v)
    if str(t)!=v or t.numerator.bit_length()>64 or t.denominator.bit_length()>64:
        raise ValueError('FRACTION_NOT_CANONICAL_OR_TOO_LARGE')
    return t


def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return tuple(p)


def add(p,t):
    return trim([(p[i] if i<len(p) else 0)+(t[i] if i<len(t) else 0) for i in range(max(len(p),len(t)))])


def minus(p):return tuple(-a for a in p)


def mul(p,t):
    out=[Q(0)]*(len(p)+len(t)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(t):out[i+j]+=a*b
    return trim(out)


def derivative(p):return trim([i*p[i] for i in range(1,len(p))] or [Q(0)])


def divrem(p,t):
    if t==(0,):raise ZeroDivisionError
    a=list(p);d=len(t)-1;b=t[-1];quo=[Q(0)]*max(1,(len(p)-len(t)+1))
    while len(a)>=len(t) and any(a):
        k=len(a)-len(t);fac=a[-1]/b;quo[k]=fac
        for j,x in enumerate(t):a[k+j]-=fac*x
        a=list(trim(a))
    return trim(quo),trim(a)


def monic(p):return trim([v/p[-1] for v in p]) if p!=(0,) else (Q(0),)


def gcd(p,t):
    while t!=(0,):p,t=t,divrem(p,t)[1]
    return monic(p)


def squarefree(p):
    if len(p)==1:return (Q(1),)
    return monic(divrem(p,gcd(p,derivative(p)))[0])


def sturm_chain(p):
    if len(p)==1:return [p]
    seq=[p,derivative(p)]
    while seq[-1]!=(0,):
        rem=divrem(seq[-2],seq[-1])[1]
        if rem==(0,):break
        seq.append(minus(rem))
    return seq


def value(p,x):
    r=Q(0)
    for coeff in reversed(p):r=r*x+coeff
    return r


def sign(v):return (v>0)-(v<0)


def variation(chain,x):
    vals=[sign(value(p,x)) for p in chain]
    vals=[v for v in vals if v]
    return sum(a!=b for a,b in zip(vals,vals[1:]))


def count(chain,l,r):
    if value(chain[0],l)==0 or value(chain[0],r)==0:
        raise ValueError('ROOT_AT_STURM_ENDPOINT')
    return variation(chain,l)-variation(chain,r)


def bound(p):
    if len(p)==1:return Q(1)
    return Q(1)+max(abs(v/p[-1]) for v in p[:-1])


def parse_source(source):
    if type(source) is not dict or set(source)!={'schema','source_id','variable','domain','atoms','formula','quantifier'}:raise ValueError('SOURCE_KEYS')
    if source['schema']!=SCHEMA or source['variable']!='x' or source['quantifier'] not in ('EXISTS','FORALL'):raise ValueError('SOURCE_SCOPE')
    if type(source['source_id']) is not str or not source['source_id'].isascii() or not 1<=len(source['source_id'])<=64 or not source['source_id'].replace('_','').isalnum():raise ValueError('SOURCE_ID')
    d=source['domain']
    if type(d) is not dict or set(d)!={'lower','upper','lower_closed','upper_closed'}:raise ValueError('DOMAIN_KEYS')
    if type(d['lower_closed']) is not bool or type(d['upper_closed']) is not bool:raise ValueError('DOMAIN_BOOL')
    if d['lower'] is None and d['lower_closed'] or d['upper'] is None and d['upper_closed']:raise ValueError('INFINITY_NOT_CLOSED')
    low=q(d['lower']) if d['lower'] is not None else None
    high=q(d['upper']) if d['upper'] is not None else None
    if low is not None and high is not None and not low<high:raise ValueError('EMPTY_OR_REVERSED_DOMAIN')
    atoms=source['atoms']
    if type(atoms) is not list or not 1<=len(atoms)<=4:raise ValueError('ATOM_LIMIT')
    polynomials=[]
    for item in atoms:
        if type(item) is not dict or set(item)!={'coeffs','relation'} or type(item['relation']) is not str or item['relation'] not in RELATIONS:raise ValueError('ATOM_SHAPE')
        cs=item['coeffs']
        if type(cs) is not list or not 1<=len(cs)<=7:raise ValueError('DEGREE_LIMIT')
        p=tuple(q(v) for v in cs)
        if len(p)>1 and p[-1]==0:raise ValueError('TRAILING_ZERO')
        polynomials.append(p)
    if sum(len(p)-1 for p in polynomials)>16:raise ValueError('COMBINED_DEGREE_LIMIT')
    node_counter=[0]
    def walk(node,depth=0):
        node_counter[0]+=1
        if node_counter[0]>128:raise ValueError('FORMULA_NODE_LIMIT')
        if depth>12 or type(node) is not dict or len(node)!=1:raise ValueError('FORMULA_TREE')
        k=next(iter(node));v=node[k]
        if k=='atom':
            if type(v) is not int or not 0<=v<len(atoms):raise ValueError('ATOM_INDEX')
        elif k in ('all','any'):
            if type(v) is not list or not 1<=len(v)<=8:raise ValueError('BOOL_BRANCH')
            for sub in v:walk(sub,depth+1)
        elif k=='not':walk(v,depth+1)
        else:raise ValueError('UNKNOWN_FORMULA_NODE')
    walk(source['formula'])
    allpolys=polynomials[:]
    if low is not None:allpolys.append((-low,Q(1)))
    if high is not None:allpolys.append((high,Q(-1)))
    return polynomials,low,high,allpolys


def evaluate_formula(node,signs,atoms):
    k=next(iter(node));v=node[k]
    if k=='atom':
        s=signs[v];rel=atoms[v]['relation']
        return {'<':s<0,'<=':s<=0,'=':s==0,'!=':s!=0,'>=':s>=0,'>':s>0}[rel]
    if k=='all':return all(evaluate_formula(t,signs,atoms) for t in v)
    if k=='any':return any(evaluate_formula(t,signs,atoms) for t in v)
    return not evaluate_formula(v,signs,atoms)


def isolations(p):
    if len(p)==1:return [],Q(1)
    b=bound(p);seq=sturm_chain(p);n=count(seq,-b,b);total=n
    if n>20:raise ValueError('ROOT_COUNT_RESOURCE_LIMIT')
    pending=[(-b,b,n,0)];sol=[];steps=0
    while pending:
        l,r,n,depth=pending.pop()
        if n==0:continue
        if depth>360:raise ValueError('ROOT_SEPARATION_RESOURCE_LIMIT')
        if n==1 and r-l<=Q(1,64):sol.append((l,r));continue
        # Avoid rational roots as split endpoints, and permit unbalanced splits.
        f=None
        for den in (2,3,5,7,11,13,17,23,31,47):
            for numer in (1,den-1):
                c=l+(r-l)*Q(numer,den)
                if l<c<r and value(p,c)!=0:
                    f=c;break
            if f is not None:break
        if f is None:raise ValueError('NO_NONROOT_SPLIT')
        n1=count(seq,l,f);n2=count(seq,f,r)
        if n1+n2!=n:raise ArithmeticError('COUNT_NOT_ADDITIVE')
        pending.append((f,r,n2,depth+1));pending.append((l,f,n1,depth+1))
        steps+=1
        if steps>15000:raise ValueError('ROOT_TREE_LIMIT')
    sol.sort()
    if len(sol)!=total:raise ArithmeticError('ROOT_PARTITION_MISMATCH')
    return sol,b


def root_sign(p,base,l,r):
    if p==(0,):return 0
    if len(p)==1:return sign(p[0])
    g=gcd(base,p)
    if len(g)>1 and count(sturm_chain(g),l,r)==1:return 0
    return sign(value(p,l))


def produce(source):
    polys,low,high,allpolys=parse_source(source)
    product=(Q(1),)
    for f in allpolys:
        if f!=(0,) and len(f)>1:product=mul(product,f)
    global_p=squarefree(product)
    roots,b=isolations(global_p)
    root_rows=[{'left':str(l),'right':str(r),'root_count':1} for l,r in roots]
    def calc(signs):
        inside=(True if low is None else (signs[len(polys)]>=0 if source['domain']['lower_closed'] else signs[len(polys)]>0)) and (True if high is None else (signs[-1]>=0 if source['domain']['upper_closed'] else signs[-1]>0))
        truth=evaluate_formula(source['formula'],signs,source['atoms'])
        return inside,truth
    cells=[]
    for k in range(len(roots)+1):
        if not roots:sample=Q(0)
        elif k==0:sample=roots[0][0]-1
        elif k==len(roots):sample=roots[-1][1]+1
        else:sample=(roots[k-1][1]+roots[k][0])/2
        signs=[sign(value(p,sample)) for p in allpolys]
        inside,truth=calc(signs)
        cells.append({'kind':'open_gap','sample':str(sample),'signs':signs,'in_domain':inside,'formula_truth':truth})
        if k<len(roots):
            l,r=roots[k]
            signs=[root_sign(p,global_p,l,r) for p in allpolys]
            inside,truth=calc(signs)
            cells.append({'kind':'algebraic_root','root_index':k,'signs':signs,'in_domain':inside,'formula_truth':truth})
    quantifier=source['quantifier']
    if quantifier=='EXISTS':
        possible=[i for i,c in enumerate(cells) if c['in_domain'] and c['formula_truth']]
        truth=bool(possible)
    else:
        possible=[i for i,c in enumerate(cells) if c['in_domain'] and not c['formula_truth']]
        truth=not bool(possible)
    return {'schema':RECEIPT,'source':source,'source_sha256':hashlib.sha256(canon(source)).hexdigest(),
       'method':'SQUAREFREE_STURM_EXHAUSTIVE_REAL_LINE_SIGN_DECOMPOSITION',
       'proof':{'global_squarefree':[str(v) for v in global_p], 'root_bound':str(b),
                'root_intervals':root_rows,'cells':cells},
       'result':{'quantifier':quantifier,'truth':truth,'decisive_cell_index':possible[0] if possible else None},
       'scope_guards':GUARDS.copy()}
