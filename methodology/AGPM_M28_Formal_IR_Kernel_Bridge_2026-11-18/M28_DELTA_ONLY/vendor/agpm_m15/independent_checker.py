"""Independent M15 verifier; DOES NOT import the producer or its polynomial code.

Proof trust: rational arithmetic, Euclidean algebra, Sturm's theorem, real
intermediate value/sign-constancy, and the explicitly stated input semantics.
No external solver, floating-point approximation, or Lean/Coq is claimed.
"""
from __future__ import annotations
import hashlib
import json
from fractions import Fraction
from dataclasses import dataclass

EXPECTED_GUARDS = {'rh_proved':False,'grh_proved':False,'bsd_proved':False,
          'complete_multivariate_qe':False,'lean_coq_checked':False,
          'general_geometry_prover':False,'external_solver_trusted':False}
SCHEMA='agpm-m15-univariate-source-v1'
RECEIPT='agpm-m15-sturm-receipt-v1'
REL={'<','<=','=','!=','>=','>'}

@dataclass(frozen=True)
class Verification:
    accepted:bool
    status:str
    detail:str


def exact_keys(doc,fields):
    if type(doc) is not dict or set(doc)!=set(fields):raise ValueError('INVALID_KEYS')


def fraction(raw):
    if type(raw) is not str or len(raw)>100:raise ValueError('INVALID_RATIONAL_TYPE')
    x=Fraction(raw)
    if str(x)!=raw or max(x.numerator.bit_length(), x.denominator.bit_length())>64:
        raise ValueError('INVALID_CANONICAL_RATIONAL')
    return x


def poly_clean(d):
    return {k:v for k,v in d.items() if v}


def poly_degree(d):return max(d) if d else -1


def poly_add(a,b):
    c=a.copy()
    for k,v in b.items():c[k]=c.get(k,Fraction())+v
    return poly_clean(c)


def poly_scale(a,s):return poly_clean({k:v*s for k,v in a.items()})


def poly_mult(a,b):
    ans={}
    for i,c in a.items():
        for j,d in b.items():ans[i+j]=ans.get(i+j,Fraction())+c*d
    return poly_clean(ans)


def poly_division(a,b):
    if not b:raise ZeroDivisionError
    rest=a.copy(); quotient={}
    while rest and poly_degree(rest)>=poly_degree(b):
        d=poly_degree(rest)-poly_degree(b)
        c=rest[poly_degree(rest)]/b[poly_degree(b)]
        quotient[d]=quotient.get(d,Fraction())+c
        rest=poly_add(rest,poly_scale({k+d:v for k,v in b.items()},-c))
    return poly_clean(quotient),rest


def poly_monic(a):return poly_scale(a,1/a[poly_degree(a)]) if a else {}


def euclidean_gcd(a,b):
    while b:a,b=b,poly_division(a,b)[1]
    return poly_monic(a)


def sqfree(a):
    if poly_degree(a)<1:return {0:Fraction(1)}
    g=euclidean_gcd(a,deriv(a))
    q,r=poly_division(a,g)
    if r:raise ValueError('NONEXACT_SQUAREFREE')
    return poly_monic(q)


def deriv(a):return poly_clean({k-1:v*k for k,v in a.items() if k})


def at(a,x):return sum((v*x**k for k,v in a.items()),Fraction(0))


def sequence(a):
    if poly_degree(a)<1:return [a]
    arr=[a,deriv(a)]
    while arr[-1]:
        rem=poly_division(arr[-2],arr[-1])[1]
        if not rem:break
        arr.append(poly_scale(rem,-1))
    return arr


def sign(z):return 1 if z>0 else -1 if z<0 else 0


def V(seq,x):
    nz=[sign(at(p,x)) for p in seq]
    nz=[s for s in nz if s]
    return sum(nz[i]!=nz[i+1] for i in range(len(nz)-1))


def root_count(seq,a,b):
    if not a<b or at(seq[0],a)==0 or at(seq[0],b)==0:
        raise ValueError('NONSTRICT_OR_ROOT_BOUNDARY')
    return V(seq,a)-V(seq,b)


def extract(source):
    exact_keys(source,('schema','source_id','variable','domain','atoms','formula','quantifier'))
    if source['schema']!=SCHEMA or source['variable']!='x' or source['quantifier'] not in ('EXISTS','FORALL'):
        raise ValueError('INVALID_THEORY_SCOPE')
    ident=source['source_id']
    if type(ident) is not str or not ident.isascii() or not 1<=len(ident)<=64 or not ident.replace('_','').isalnum():raise ValueError('SOURCE_ID')
    d=source['domain'];exact_keys(d,('lower','upper','lower_closed','upper_closed'))
    if type(d['lower_closed']) is not bool or type(d['upper_closed']) is not bool:raise ValueError('BOUNDARY_FLAG_TYPE')
    if (d['lower'] is None and d['lower_closed']) or (d['upper'] is None and d['upper_closed']):raise ValueError('CLOSED_INFINITY')
    low=fraction(d['lower']) if d['lower'] is not None else None
    high=fraction(d['upper']) if d['upper'] is not None else None
    if low is not None and high is not None and not low<high:raise ValueError('INVALID_DOMAIN')
    atoms=source['atoms']
    if type(atoms) is not list or not 1<=len(atoms)<=4:raise ValueError('TOO_MANY_ATOMS')
    polynomials=[]
    for atom in atoms:
        exact_keys(atom,('coeffs','relation'))
        if type(atom['relation']) is not str or atom['relation'] not in REL:raise ValueError('INVALID_RELATION')
        coeffs=atom['coeffs']
        if type(coeffs) is not list or not 1<=len(coeffs)<=7:raise ValueError('POLYNOMIAL_LENGTH')
        c=[fraction(v) for v in coeffs]
        if len(c)>1 and not c[-1]:raise ValueError('NONCANONICAL_POLYNOMIAL')
        polynomials.append(poly_clean(dict(enumerate(c))))
    if sum(poly_degree(p) if p else 0 for p in polynomials)>16:raise ValueError('COMBINED_DEGREE_LIMIT')
    nodes=[0]
    def node(n,depth=0):
        nodes[0]+=1
        if nodes[0]>128:raise ValueError('BOOLEAN_NODE_LIMIT')
        if depth>12 or type(n) is not dict or len(n)!=1:raise ValueError('BOOLEAN_AST')
        k,v=next(iter(n.items()))
        if k=='atom':
            if type(v) is not int or v<0 or v>=len(atoms):raise ValueError('BOOLEAN_INDEX')
        elif k in ('all','any'):
            if type(v) is not list or not 1<=len(v)<=8:raise ValueError('BOOLEAN_FANOUT')
            for sub in v:node(sub,depth+1)
        elif k=='not':node(v,depth+1)
        else:raise ValueError('UNSUPPORTED_BOOLEAN_TAG')
    node(source['formula'])
    ps=polynomials[:]
    if low is not None:ps.append({0:-low,1:Fraction(1)})
    if high is not None:ps.append({0:high,1:Fraction(-1)})
    return polynomials,ps,low,high


def global_roots_poly(polys):
    combined={0:Fraction(1)}
    for p in polys:
        if poly_degree(p)>0:combined=poly_mult(combined,p)
    return sqfree(combined)


def cauchy_bound(p):
    d=poly_degree(p)
    if d==0:return Fraction(1)
    return 1+max([abs(c/p[d]) for k,c in p.items() if k!=d] or [Fraction(0)])


def poly_repr(p):return [str(p.get(i,Fraction(0))) for i in range(poly_degree(p)+1)]


def formula(node,ss,atoms):
    k,v=next(iter(node.items()))
    if k=='atom':
        s=ss[v];rel=atoms[v]['relation']
        if rel=='<':return s<0
        if rel=='<=':return s<=0
        if rel=='=':return s==0
        if rel=='!=':return s!=0
        if rel=='>=':return s>=0
        return s>0
    if k=='all':return all(formula(sub,ss,atoms) for sub in v)
    if k=='any':return any(formula(sub,ss,atoms) for sub in v)
    return not formula(v,ss,atoms)


def real_root_sign(p,p_global,l,r):
    if not p:return 0
    if poly_degree(p)==0:return sign(p.get(0,0))
    common=euclidean_gcd(p_global,p)
    if poly_degree(common)>0:
        m=root_count(sequence(common),l,r)
        if m not in (0,1):raise ValueError('GCD_TOO_MANY_ROOTS')
        if m==1:return 0
    # No other roots of ANY source polynomial can lie in the isolating
    # interval; hence the left endpoint sign is the sign at this root.
    return sign(at(p,l))


def checked(receipt):
    exact_keys(receipt,('schema','source','source_sha256','method','proof','result','scope_guards'))
    if receipt['schema']!=RECEIPT or receipt['method']!='SQUAREFREE_STURM_EXHAUSTIVE_REAL_LINE_SIGN_DECOMPOSITION':raise ValueError('RECEIPT_ID')
    if receipt['scope_guards']!=EXPECTED_GUARDS or any(type(t) is not bool for t in receipt['scope_guards'].values()):raise ValueError('GUARD_PROMOTION')
    src=receipt['source'];atoms,polys,low,high=extract(src)
    raw=(json.dumps(src,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
    if receipt['source_sha256']!=hashlib.sha256(raw).hexdigest():raise ValueError('SOURCE_DIGEST')
    p=global_roots_poly(polys)
    proof=receipt['proof'];exact_keys(proof,('global_squarefree','root_bound','root_intervals','cells'))
    if proof['global_squarefree']!=poly_repr(p):raise ValueError('GLOBAL_POLYNOMIAL_CHANGED')
    B=cauchy_bound(p)
    if proof['root_bound']!=str(B):raise ValueError('UNJUSTIFIED_GLOBAL_BOUND')
    roots=proof['root_intervals']
    if type(roots) is not list or len(roots)>20:raise ValueError('ROOT_LIST_LIMIT')
    seq=sequence(p);n=0;prev=None;parsed=[]
    if at(p,-B)==0 or at(p,B)==0:raise ValueError('INVALID_CAUCHY_BOUND')
    for item in roots:
        exact_keys(item,('left','right','root_count'))
        if type(item['root_count']) is not int or item['root_count']!=1:raise ValueError('SINGLE_ROOT_FLAG')
        a=fraction(item['left']);b=fraction(item['right'])
        if not -B<a<b<B or (prev is not None and a<prev):raise ValueError('ROOT_ORDER_OR_BOUND')
        if root_count(seq,a,b)!=1:raise ValueError('UNVERIFIED_ROOT_INTERVAL')
        if b-a>Fraction(1,64):raise ValueError('ROOT_INTERVAL_TOO_COARSE')
        parsed.append((a,b));prev=b;n+=1
    if root_count(seq,-B,B)!=n:raise ValueError('ROOTS_NOT_EXHAUSTED')
    cells=proof['cells']
    if type(cells) is not list or len(cells)!=2*n+1:raise ValueError('INCOMPLETE_CELL_PARTITION')
    def cell_values(ss):
        ok1=True if low is None else (ss[len(atoms)]>=0 if src['domain']['lower_closed'] else ss[len(atoms)]>0)
        ok2=True if high is None else (ss[-1]>=0 if src['domain']['upper_closed'] else ss[-1]>0)
        return ok1 and ok2, formula(src['formula'],ss,src['atoms'])
    for index,row in enumerate(cells):
        if index%2==0:
            exact_keys(row,('kind','sample','signs','in_domain','formula_truth'))
            if row['kind']!='open_gap':raise ValueError('BAD_GAP_TYPE')
            t=fraction(row['sample']);j=index//2
            if n==0:pass
            elif j==0 and not t<parsed[0][0]:raise ValueError('GAP_SAMPLE_WRONG_SIDE')
            elif j==n and not t>parsed[-1][1]:raise ValueError('GAP_SAMPLE_WRONG_SIDE')
            elif 0<j<n and not parsed[j-1][1]<=t<=parsed[j][0]:raise ValueError('GAP_SAMPLE_WRONG_MIDDLE')
            ss=[sign(at(z,t)) for z in polys]
            if at(p,t)==0:raise ValueError('GAP_SAMPLE_IS_ROOT')
        else:
            exact_keys(row,('kind','root_index','signs','in_domain','formula_truth'))
            j=index//2
            if row['kind']!='algebraic_root' or type(row['root_index']) is not int or row['root_index']!=j:raise ValueError('ROOT_CELL_INDEX')
            ss=[real_root_sign(z,p,*parsed[j]) for z in polys]
        if type(row['signs']) is not list or row['signs']!=ss or any(type(v) is not int or v not in (-1,0,1) for v in row['signs']):raise ValueError('INVALID_SIGN_CERTIFICATE')
        inside,truth=cell_values(ss)
        if type(row['in_domain']) is not bool or type(row['formula_truth']) is not bool or row['in_domain']!=inside or row['formula_truth']!=truth:raise ValueError('INVALID_REGION_TRUTH')
    result=receipt['result'];exact_keys(result,('quantifier','truth','decisive_cell_index'))
    if result['quantifier']!=src['quantifier'] or type(result['truth']) is not bool:raise ValueError('QUANTIFIER_OR_RESULT_TYPE')
    if src['quantifier']=='EXISTS':
        candidates=[i for i,r in enumerate(cells) if r['in_domain'] and r['formula_truth']]
        desired=bool(candidates)
    else:
        candidates=[i for i,r in enumerate(cells) if r['in_domain'] and not r['formula_truth']]
        desired=not bool(candidates)
    expected_index=candidates[0] if candidates else None
    actual_index=result['decisive_cell_index']
    if expected_index is None:
        if actual_index is not None:raise ValueError('UNSOUND_NULL_DECISIVE_CELL')
    elif type(actual_index) is not int or actual_index!=expected_index:
        raise ValueError('UNSOUND_DECISIVE_CELL_TYPE_OR_INDEX')
    if result['truth']!=desired:raise ValueError('UNSOUND_QUANTIFIER_CLAIM')
    return {'roots':n,'cells':len(cells),'quantifier':src['quantifier'],'truth':desired,
            'decisive_cell_index':result['decisive_cell_index']}


def verify(receipt):
    try:return Verification(True,'ACCEPTED',json.dumps(checked(receipt),sort_keys=True))
    except (KeyError,TypeError,ValueError,ArithmeticError,ZeroDivisionError,OverflowError,IndexError,RecursionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {str(e)[:160]}')
