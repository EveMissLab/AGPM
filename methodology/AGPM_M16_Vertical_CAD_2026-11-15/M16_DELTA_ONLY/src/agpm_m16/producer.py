"""Untrusted M16 finite receipt producer, using dense rational polynomials.

The independent checker does NOT import this module or its polynomial routines.
A proof is produced only when EVERY critical base-section is rational and all
critical roots have been exhausted using exact Sturm root counts.
"""
from __future__ import annotations
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations
from math import gcd, isqrt, lcm
import hashlib, json

SCHEMA='agpm-m16-vertical-affine-source-v1'
RECEIPT='agpm-m16-vertical-cad-receipt-v1'
METHOD='RATIONAL_CRITICAL_BASE_VERTICAL_AFFINE_SIGN_INVARIANT_CAD'
RELATIONS={'=','!=','<','<=','>','>='}
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,
        'lean_coq_checked':False,'full_two_variable_cad':False,
        'general_quantifier_elimination':False,'irrational_base_sections_supported':False,
        'all_nonlinear_geometries_supported':False}

class Unknown(Exception):
    """Unsupported or exhausted: never equivalent to proposition false."""


def canon(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')


def q(v):
    if type(v) is not str or len(v)>90:raise ValueError('NONSTRING_FRACTION')
    a=Q(v)
    if str(a)!=v or max(a.numerator.bit_length(),a.denominator.bit_length())>40:
        raise ValueError('INVALID_CANONICAL_FRACTION')
    return a


def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return tuple(p)


def plus(a,b):return trim([(a[i] if i<len(a) else Q(0))+(b[i] if i<len(b) else Q(0)) for i in range(max(len(a),len(b)))])
def negate(a):return tuple(-x for x in a)
def minus(a,b):return plus(a,negate(b))

def mul(a,b):
    res=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):res[i+j]+=x*y
    return trim(res)

def deriv(a):return trim([k*a[k] for k in range(1,len(a))] or [Q(0)])

def divrem(a,b):
    if b==(0,):raise ZeroDivisionError
    r=list(a);v=[Q(0)]*max(1,len(a)-len(b)+1)
    while len(r)>=len(b) and any(r):
        i=len(r)-len(b);c=r[-1]/b[-1];v[i]=c
        for k,z in enumerate(b):r[i+k]-=c*z
        r=list(trim(r))
    return trim(v),trim(r)

def monic(a):return tuple(x/a[-1] for x in a) if a!=(0,) else (Q(0),)

def gcdpoly(a,b):
    while b!=(0,):a,b=b,divrem(a,b)[1]
    return monic(a)

def squarefree(a):
    if len(a)<2:return (Q(1),)
    v,r=divrem(a,gcdpoly(a,deriv(a)))
    if r!=(0,):raise ArithmeticError('NOT_EXACT_SQUAREFREE')
    return monic(v)

def polyval(a,x):
    z=Q(0)
    for k in reversed(a):z=z*x+k
    return z

def sign(z):return (z>0)-(z<0)

def sturm(a):
    if len(a)<2:return [a]
    out=[a,deriv(a)]
    while True:
        rem=divrem(out[-2],out[-1])[1]
        if rem==(0,):break
        out.append(negate(rem))
    return out

def variation(chain,x):
    ss=[sign(polyval(p,x)) for p in chain];ss=[z for z in ss if z]
    return sum(ss[i]!=ss[i+1] for i in range(len(ss)-1))

def root_bound(p):
    if len(p)<2:return Q(1)
    return Q(1)+max(abs(z/p[-1]) for z in p[:-1])

def distinct_real_root_count(p):
    if len(p)<2:return 0
    b=root_bound(p); seq=sturm(p)
    if polyval(p,-b)==0 or polyval(p,b)==0:raise ArithmeticError('INVALID_CAUCHY_BOUND')
    return variation(seq,-b)-variation(seq,b)


def divisors(n):
    n=abs(n)
    if n==0:return [0]
    if n>300000:raise Unknown('RATIONAL_ROOT_DIVISOR_BUDGET')
    d=set()
    for i in range(1,isqrt(n)+1):
        if n%i==0:d.add(i);d.add(n//i)
    return sorted(d)


def rational_critical_roots(p):
    if len(p)<2:return []
    scale=lcm(*(v.denominator for v in p));v=[int(z*scale) for z in p]
    g=reduce(gcd,(abs(x) for x in v if x),0);v=[x//g for x in v]
    zeros=[]
    if v[0]==0:
        zeros.append(Q(0))
        while len(v)>1 and v[0]==0:v.pop(0)
    if len(v)>1:
        numer=divisors(v[0]);denom=divisors(v[-1]);
        if len(numer)*len(denom)>10000:raise Unknown('RATIONAL_ROOT_CANDIDATE_BUDGET')
        for a in numer:
            for b in denom:
                if b==0:continue
                for s in (-1,1):
                    root=Q(s*a,b)
                    if polyval(p,root)==0:zeros.append(root)
    roots=sorted(set(zeros))
    if len(roots)!=distinct_real_root_count(p):raise Unknown('NONRATIONAL_CRITICAL_X_ROOT')
    if len(roots)>18:raise Unknown('TOO_MANY_CRITICAL_ROOTS')
    return roots


def parsedom(d):
    if type(d) is not dict or set(d)!={'lower','upper','lower_closed','upper_closed'}:
        raise ValueError('DOMAIN_SCHEMA')
    if type(d['lower_closed']) is not bool or type(d['upper_closed']) is not bool:raise ValueError('DOMAIN_FLAG_TYPE')
    if (d['lower'] is None and d['lower_closed']) or (d['upper'] is None and d['upper_closed']):raise ValueError('CLOSED_INFINITY')
    lo=q(d['lower']) if d['lower'] is not None else None
    hi=q(d['upper']) if d['upper'] is not None else None
    if lo is not None and hi is not None and lo>=hi:raise ValueError('EMPTY_DOMAIN')
    return lo,hi,d['lower_closed'],d['upper_closed']


def parse(source):
    if type(source) is not dict or set(source)!={'schema','source_id','variables','domain','atoms','formula','quantifier'}:raise ValueError('SOURCE_SCHEMA')
    if source['schema']!=SCHEMA or source['variables']!=['x','y'] or source['quantifier'] not in ('EXISTS','FORALL'):raise ValueError('SOURCE_DOMAIN')
    sid=source['source_id']
    if type(sid) is not str or not 1<=len(sid)<=64 or not sid.isascii() or not sid.replace('_','').isalnum():raise ValueError('ID')
    if type(source['domain']) is not dict or set(source['domain'])!={'x','y'}:raise ValueError('DOMAIN_AXES')
    dx,dy=parsedom(source['domain']['x']),parsedom(source['domain']['y'])
    atoms=source['atoms']
    if type(atoms) is not list or not 1<=len(atoms)<=6:raise ValueError('ATOM_LIMIT')
    parsed=[]
    for atom in atoms:
        if type(atom) is not dict or set(atom)!={'a','b','relation'} or atom['relation'] not in RELATIONS or type(atom['relation']) is not str:raise ValueError('ATOM_SHAPE')
        coeff=[]
        for key in ('a','b'):
            v=atom[key]
            if type(v) is not list or not 1<=len(v)<=4:raise ValueError('X_DEGREE_LIMIT')
            p=tuple(q(x) for x in v)
            if len(p)>1 and p[-1]==0:raise ValueError('TRAILING_ZERO')
            coeff.append(p)
        parsed.append((coeff[0],coeff[1]))
    counter=[0]
    def walk(node,depth=0):
        counter[0]+=1
        if counter[0]>96 or depth>12 or type(node) is not dict or len(node)!=1:raise ValueError('FORMULA_BUDGET')
        k=next(iter(node));v=node[k]
        if k=='atom':
            if type(v) is not int or not 0<=v<len(atoms):raise ValueError('FORMULA_ATOM')
        elif k in ('all','any'):
            if type(v) is not list or not 1<=len(v)<=8:raise ValueError('FORMULA_ARITY')
            for t in v:walk(t,depth+1)
        elif k=='not':walk(v,depth+1)
        else:raise ValueError('FORMULA_TAG')
    walk(source['formula'])
    return parsed,dx,dy


def all_equations(parsed,dx,dy):
    equations=list(parsed)
    if dx[0] is not None:equations.append(((Q(0),),(-dx[0],Q(1))))
    if dx[1] is not None:equations.append(((Q(0),),(dx[1],Q(-1))))
    if dy[0] is not None:equations.append(((Q(1),),(-dy[0],)))
    if dy[1] is not None:equations.append(((Q(-1),),(dy[1],)))
    return equations


def projection_polys(equations):
    out=set()
    def add(p):
        if len(p)>1:out.add(monic(p))
    for a,b in equations:
        if a!=(0,):add(a)
        else:add(b) # x-only atom: its sign requires its own root sections
    for (a,b),(c,d) in combinations(equations,2):add(minus(mul(a,d),mul(c,b)))
    ans=sorted(out,key=lambda t:(len(t),tuple(str(x) for x in t)))
    if sum(len(p)-1 for p in ans)>27 or len(ans)>36:raise Unknown('PROJECTION_DEGREE_BUDGET')
    return ans


def projection_product(polys):
    p=(Q(1),)
    for z in polys:p=mul(p,z)
    if len(p)>28:raise Unknown('PROJECTION_DEGREE_BUDGET')
    return squarefree(p)


def on_domain(v,dom):
    l,r,lc,rc=dom
    return (l is None or (v>=l if lc else v>l)) and (r is None or (v<=r if rc else v<r))


def bool_formula(node,sgns,atoms):
    k=next(iter(node));v=node[k]
    if k=='atom':
        s=sgns[v];rel=atoms[v]['relation']
        return {'<':s<0,'<=':s<=0,'=':s==0,'!=':s!=0,'>':s>0,'>=':s>=0}[rel]
    if k=='all':return all(bool_formula(z,sgns,atoms) for z in v)
    if k=='any':return any(bool_formula(z,sgns,atoms) for z in v)
    return not bool_formula(v,sgns,atoms)


def x_samples(roots,b):
    result=[]
    for i in range(len(roots)+1):
        if i==0:t=-b-Q(1)
        elif i==len(roots):t=b+Q(1)
        else:t=(roots[i-1]+roots[i])/2
        result.append(('open_x',t))
        if i<len(roots):result.append(('section_x',roots[i]))
    return result


def one_x_cell(x,kind,parsed,equations,dx,dy,source):
    roots={}
    for j,(a,b) in enumerate(equations):
        z=polyval(a,x)
        if z!=0:
            y=-polyval(b,x)/z
            roots.setdefault(y,[]).append(j)
    root_rows=[{'y_at_sample':str(y),'vanishing_equation_ids':idx} for y,idx in sorted(roots.items())]
    sorted_ys=sorted(roots)
    cell_rows=[]
    for k in range(len(sorted_ys)+1):
        if k==0:y=sorted_ys[0]-1 if sorted_ys else Q(0)
        elif k==len(sorted_ys):y=sorted_ys[-1]+1
        else:y=(sorted_ys[k-1]+sorted_ys[k])/2
        for target_kind,target_y in [('open_y',y)]+([('section_y',sorted_ys[k])] if k<len(sorted_ys) else []):
            signs=[sign(polyval(a,x)*target_y+polyval(b,x)) for a,b in parsed]
            inside=on_domain(x,dx) and on_domain(target_y,dy)
            truth=bool_formula(source['formula'],signs,source['atoms'])
            cell_rows.append({'kind':target_kind,'y_sample':str(target_y),
                              'atom_signs':signs,'in_domain':inside,'formula_truth':truth})
    return {'kind':kind,'x_sample':str(x),'y_roots':root_rows,'cells':cell_rows}


def produce(source):
    parsed,dx,dy=parse(source)
    eqs=all_equations(parsed,dx,dy)
    factors=projection_polys(eqs)
    p=projection_product(factors)
    roots=rational_critical_roots(p)
    b=root_bound(p)
    xc=[one_x_cell(x,kind,parsed,eqs,dx,dy,source) for kind,x in x_samples(roots,b)]
    if sum(len(item['cells']) for item in xc)>800:raise Unknown('MAX_2D_CELL_BUDGET')
    decisive=None
    for i,xc_i in enumerate(xc):
        for j,c in enumerate(xc_i['cells']):
            if c['in_domain'] and (c['formula_truth'] if source['quantifier']=='EXISTS' else not c['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=(decisive is not None) if source['quantifier']=='EXISTS' else (decisive is None)
    return {'schema':RECEIPT,'source':source,'source_sha256':hashlib.sha256(canon(source)).hexdigest(),
            'method':METHOD,'proof':{'projection_factors':[[str(v) for v in f] for f in factors],
                                    'global_squarefree':[str(v) for v in p],
                                    'root_bound':str(b),'x_critical_roots':[str(v) for v in roots],
                                    'x_cells':xc},
            'result':{'quantifier':source['quantifier'],'truth':truth,
                      'decisive_cell':decisive},'scope_guards':dict(GUARDS)}
