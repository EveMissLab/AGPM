"""M16 independent source-to-verdict verifier (sparse-polynomial implementation).

Never imports M16 producer or relies on its intermediate polynomial choices.
The trusted mathematics are Euclidean polynomial algebra, Sturm's distinct-root
count theorem, the real intermediate value theorem, and the root-order
invariance of vertical-affine functions when leading coefficients and pairwise
resultants do not vanish on a connected base interval.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
import hashlib,json

SCHEMA='agpm-m16-vertical-affine-source-v1'
RECEIPT='agpm-m16-vertical-cad-receipt-v1'
METHOD='RATIONAL_CRITICAL_BASE_VERTICAL_AFFINE_SIGN_INVARIANT_CAD'
SCOPE={'rh_proved':False,'grh_proved':False,'bsd_proved':False,
       'lean_coq_checked':False,'full_two_variable_cad':False,
       'general_quantifier_elimination':False,'irrational_base_sections_supported':False,
       'all_nonlinear_geometries_supported':False}
REL={'<','<=','>','>=','=','!='}

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def strict(obj,fields):
    if type(obj) is not dict or set(obj)!=set(fields):raise ValueError('SCHEMA_FIELDS')


def typed_equal(a,b):
    """Prevent Python False == 0 and True == 1 from accepting forged receipts."""
    if type(a) is not type(b):return False
    if type(a) is dict:
        return a.keys()==b.keys() and all(typed_equal(a[k],b[k]) for k in a)
    if type(a) is list:
        return len(a)==len(b) and all(typed_equal(x,y) for x,y in zip(a,b))
    return a==b


def rat(v,source=True):
    if type(v) is not str or not 1<=len(v)<=120:raise ValueError('RATIONAL_STRING_REQUIRED')
    z=F(v)
    if str(z)!=v or (source and max(z.numerator.bit_length(),z.denominator.bit_length())>40):raise ValueError('NONCANONICAL_RATIONAL')
    if max(z.numerator.bit_length(),z.denominator.bit_length())>8192:raise ValueError('RATIONAL_RESOURCE_LIMIT')
    return z


def clean(p):return {k:v for k,v in p.items() if v}

def add(a,b):
    result=a.copy()
    for i,v in b.items():result[i]=result.get(i,F(0))+v
    return clean(result)

def neg(a):return {k:-v for k,v in a.items()}

def sub(a,b):return add(a,neg(b))

def mult(a,b):
    r={}
    for i,aa in a.items():
        for j,bb in b.items():r[i+j]=r.get(i+j,F(0))+aa*bb
    return clean(r)

def degree(p):return max(p) if p else -1

def leading(p):return p[degree(p)]

def scale(p,z):return clean({i:v*z for i,v in p.items()})

def monic(p):return scale(p,F(1)/leading(p)) if p else {}

def division(a,b):
    if not b:raise ZeroDivisionError
    r=a.copy();quot={};steps=0
    while r and degree(r)>=degree(b):
        diff=degree(r)-degree(b);coef=leading(r)/leading(b)
        quot[diff]=quot.get(diff,F(0))+coef
        r=sub(r,{k+diff:v*coef for k,v in b.items()})
        steps+=1
        if steps>100:raise ValueError('DIVISION_BUDGET')
    return clean(quot),r

def euclid(a,b):
    while b:a,b=b,division(a,b)[1]
    return monic(a)

def differentiate(p):return clean({k-1:v*k for k,v in p.items() if k>0})

def sf(p):
    if degree(p)<1:return {0:F(1)}
    val,rem=division(p,euclid(p,differentiate(p)))
    if rem:raise ValueError('NONEXACT_SQUAREFREE')
    return monic(val)

def poly_at(p,x):
    # Horner with sparse coefficients, deliberately unlike producer's dense representation
    return sum((v*x**i for i,v in p.items()),F(0))

def signed(z):return 1 if z>0 else -1 if z<0 else 0

def chain(p):
    if degree(p)<1:return [p]
    arr=[p,differentiate(p)]
    while True:
        r=division(arr[-2],arr[-1])[1]
        if not r:break
        arr.append(neg(r))
        if len(arr)>35:raise ValueError('STURM_CHAIN_LIMIT')
    return arr

def changes(ss):
    ss=[s for s in ss if s]
    return sum(ss[k]!=ss[k+1] for k in range(len(ss)-1))

def sturm_at(arr,x):return changes([signed(poly_at(p,x)) for p in arr])

def bound(p):
    if degree(p)<1:return F(1)
    lead=leading(p)
    return F(1)+max([abs(c/lead) for k,c in p.items() if k!=degree(p)] or [F(0)])

def dense(p):return [str(p.get(i,F(0))) for i in range(degree(p)+1)] if p else ['0']

def from_list(v):
    if type(v) is not list or not 1<=len(v)<=4:raise ValueError('INVALID_DEGREE')
    z=[rat(c) for c in v]
    if len(v)>1 and z[-1]==0:raise ValueError('TRAILING_COEFFICIENT_ZERO')
    return clean(dict(enumerate(z)))


def dom(d):
    strict(d,['lower','upper','lower_closed','upper_closed'])
    if type(d['lower_closed']) is not bool or type(d['upper_closed']) is not bool:raise ValueError('NONBOOL_DOMAIN')
    if (d['lower'] is None and d['lower_closed']) or (d['upper'] is None and d['upper_closed']):raise ValueError('INFINITE_ENDPOINT_CLOSED')
    lo=rat(d['lower']) if d['lower'] is not None else None
    hi=rat(d['upper']) if d['upper'] is not None else None
    if lo is not None and hi is not None and lo>=hi:raise ValueError('INVALID_DOMAIN_ORDER')
    return lo,hi,d['lower_closed'],d['upper_closed']


def source_parts(src):
    strict(src,['schema','source_id','variables','domain','atoms','formula','quantifier'])
    if src['schema']!=SCHEMA or src['variables']!=['x','y'] or src['quantifier'] not in ('FORALL','EXISTS'):raise ValueError('SOURCE_SCOPE')
    sid=src['source_id']
    if type(sid) is not str or not sid.isascii() or not 1<=len(sid)<=64 or not sid.replace('_','').isalnum():raise ValueError('BAD_ID')
    strict(src['domain'],['x','y']);dx=dom(src['domain']['x']);dy=dom(src['domain']['y'])
    atoms=src['atoms']
    if type(atoms) is not list or not 1<=len(atoms)<=6:raise ValueError('ATOM_COUNT')
    eq=[]
    for a in atoms:
        strict(a,['a','b','relation'])
        if type(a['relation']) is not str or a['relation'] not in REL:raise ValueError('RELATION')
        eq.append((from_list(a['a']),from_list(a['b'])))
    counter=[0]
    def walk(node,depth=0):
        counter[0]+=1
        if depth>12 or counter[0]>96 or type(node) is not dict or len(node)!=1:raise ValueError('FORMULA_STRUCTURE')
        k,v=next(iter(node.items()))
        if k=='atom':
            if type(v) is not int or not 0<=v<len(eq):raise ValueError('ATOM_INDEX')
        elif k in ('all','any'):
            if type(v) is not list or not 1<=len(v)<=8:raise ValueError('BOOL_ARITY')
            for q in v:walk(q,depth+1)
        elif k=='not':walk(v,depth+1)
        else:raise ValueError('FORMULA_KIND')
    walk(src['formula'])
    extra=eq[:]
    if dx[0] is not None:extra.append(({},clean({0:-dx[0],1:F(1)})))
    if dx[1] is not None:extra.append(({},clean({0:dx[1],1:F(-1)})))
    if dy[0] is not None:extra.append(({0:F(1)},clean({0:-dy[0]})))
    if dy[1] is not None:extra.append(({0:F(-1)},clean({0:dy[1]})))
    return eq,extra,dx,dy


def projection(eqs):
    base=[]
    for a,b in eqs:
        if a:base.append(a)
        else:base.append(b) # x-only polynomial roots can change formula truth
    for (a,b),(c,d) in combinations(eqs,2):base.append(sub(mult(a,d),mult(c,b)))
    norm={tuple(dense(monic(t))) for t in base if degree(t)>0}
    polys=sorted((from_dense_unbounded(z) for z in norm),key=lambda t:(degree(t),tuple(dense(t))))
    if len(polys)>36 or sum(degree(z) for z in polys)>27:raise ValueError('PROJECTION_TOO_LARGE')
    return polys


def from_dense_unbounded(strings):return clean({i:rat(t,False) for i,t in enumerate(strings)})


def global_poly(ps):
    p={0:F(1)}
    for t in ps:p=mult(p,t)
    if degree(p)>27:raise ValueError('PROJECTION_DEGREE_OVERFLOW')
    return sf(p)


def contains(x,d):
    l,r,lc,rc=d
    return (l is None or (x>=l if lc else x>l)) and (r is None or (x<=r if rc else x<r))


def semantic(node,signs,atoms):
    k,v=next(iter(node.items()))
    if k=='atom':
        s=signs[v];r=atoms[v]['relation']
        if r=='<':return s<0
        if r=='<=':return s<=0
        if r=='=':return s==0
        if r=='!=':return s!=0
        if r=='>':return s>0
        return s>=0
    if k=='all':return all(semantic(c,signs,atoms) for c in v)
    if k=='any':return any(semantic(c,signs,atoms) for c in v)
    return not semantic(v,signs,atoms)


def x_basis(roots,B):
    out=[]
    for i in range(len(roots)+1):
        if i==0:x=-B-1
        elif i==len(roots):x=B+1
        else:x=(roots[i-1]+roots[i])/2
        out.append(('open_x',x))
        if i<len(roots):out.append(('section_x',roots[i]))
    return out


def validate_root_list(p,roots,B):
    if type(roots) is not list or len(roots)>18:raise ValueError('ROOT_LIST_SHAPE')
    xs=[rat(v,False) for v in roots]
    if xs!=sorted(set(xs)):raise ValueError('UNORDERED_DUPLICATE_ROOTS')
    if not all(-B<x<B and poly_at(p,x)==0 for x in xs):raise ValueError('SPURIOUS_ROOT')
    st=chain(p)
    if poly_at(p,-B)==0 or poly_at(p,B)==0:raise ValueError('BOUND_IS_ROOT')
    if sturm_at(st,-B)-sturm_at(st,B)!=len(xs):raise ValueError('CRITICAL_ROOTS_OMITTED')
    return xs


def expected_x(x,kind,source,eq,extras,dx,dy):
    y_to_ids={}
    for i,(a,b) in enumerate(extras):
        aa=poly_at(a,x)
        if aa:
            yroot=-poly_at(b,x)/aa
            y_to_ids.setdefault(yroot,[]).append(i)
    ys=sorted(y_to_ids)
    rows=[{'y_at_sample':str(y),'vanishing_equation_ids':y_to_ids[y]} for y in ys]
    cells=[]
    for j in range(len(ys)+1):
        if j==0:y=ys[0]-1 if ys else F(0)
        elif j==len(ys):y=ys[-1]+1
        else:y=(ys[j-1]+ys[j])/2
        checks=[('open_y',y)]
        if j<len(ys):checks.append(('section_y',ys[j]))
        for label,tt in checks:
            signs=[signed(poly_at(a,x)*tt+poly_at(b,x)) for a,b in eq]
            cells.append({'kind':label,'y_sample':str(tt),'atom_signs':signs,
                          'in_domain':contains(x,dx) and contains(tt,dy),
                          'formula_truth':semantic(source['formula'],signs,source['atoms'])})
    return {'kind':kind,'x_sample':str(x),'y_roots':rows,'cells':cells}


def check_core(receipt):
    strict(receipt,['schema','source','source_sha256','method','proof','result','scope_guards'])
    if receipt['schema']!=RECEIPT or receipt['method']!=METHOD:raise ValueError('PROOF_TYPE')
    if receipt['scope_guards']!=SCOPE or any(type(v) is not bool for v in receipt['scope_guards'].values()):raise ValueError('PROOF_PROMOTION')
    source=receipt['source']; eq,extras,dx,dy=source_parts(source)
    serialized=(json.dumps(source,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
    if receipt['source_sha256']!=hashlib.sha256(serialized).hexdigest():raise ValueError('SOURCE_HASH')
    factors=projection(extras)
    p=global_poly(factors)
    proof=receipt['proof']
    strict(proof,['projection_factors','global_squarefree','root_bound','x_critical_roots','x_cells'])
    if proof['projection_factors']!=[dense(z) for z in factors]:raise ValueError('PROJECTION_FACTOR_TAMPER')
    if proof['global_squarefree']!=dense(p):raise ValueError('PROJECTION_SQUAREFREE_TAMPER')
    B=bound(p)
    if proof['root_bound']!=str(B):raise ValueError('BOUND_TAMPER')
    xs=validate_root_list(p,proof['x_critical_roots'],B)
    expected_base=x_basis(xs,B)
    rows=proof['x_cells']
    if type(rows) is not list or len(rows)!=len(expected_base):raise ValueError('BASE_PARTITION_INCOMPLETE')
    if sum(len(z.get('cells',[])) if type(z) is dict and type(z.get('cells')) is list else 9999 for z in rows)>800:
        raise ValueError('TOO_MANY_CELLS')
    # Each exact rational x-section and each sign-invariant open x-sector
    # independently reconstructs ALL vertical roots and intermediate strips.
    decisive=None
    for i,(label,x) in enumerate(expected_base):
        expected=expected_x(x,label,source,eq,extras,dx,dy)
        if not typed_equal(rows[i],expected):raise ValueError(f'FALSE_LIFT_OR_SIGN_CELL_{i}')
        for j,c in enumerate(expected['cells']):
            if c['in_domain'] and (c['formula_truth'] if source['quantifier']=='EXISTS' else not c['formula_truth']):
                if decisive is None:decisive=[i,j]
    result=receipt['result'];strict(result,['quantifier','truth','decisive_cell'])
    truth=(decisive is not None) if source['quantifier']=='EXISTS' else (decisive is None)
    if (result['quantifier']!=source['quantifier'] or type(result['truth']) is not bool
            or result['truth']!=truth or not typed_equal(result['decisive_cell'],decisive)):
        raise ValueError('FALSE_QUANTIFIER_CLAIM')
    return len(xs),sum(len(a['cells']) for a in rows),truth


def verify(receipt):
    try:
        nr,ncells,truth=check_core(receipt)
        return Verification(True,'ACCEPTED',f'critical_roots={nr} cells={ncells} truth={truth}')
    except (ValueError,KeyError,TypeError,ZeroDivisionError,OverflowError,ArithmeticError,IndexError,AttributeError,RecursionError) as e:
        return Verification(False,'REJECTED',str(e))

if __name__=='__main__':
    import sys
    result=verify(json.load(sys.stdin))
    print(('M16_CHECKER: PASS | ' if result.accepted else 'M16_CHECKER: REJECT | ')+result.detail)
    if not result.accepted:sys.exit(1)
