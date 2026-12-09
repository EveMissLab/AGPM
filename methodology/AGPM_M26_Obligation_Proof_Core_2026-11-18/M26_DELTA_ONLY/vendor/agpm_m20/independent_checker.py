"""M20 independent verifier. No import of producer.py or projection.py.

Rebuilds determinantal subresultants by COLUMN recursion rather than
producer's ROW recursion; checks their specialized gcd ranks independently
with Euclid, exhausts exact Sturm rational y isolations and symbol cells.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations
import hashlib
from . import algebra as a,source as s

SCHEMA='agpm-m20-higher-fiber-subresultant-cad-receipt-v1'
METHOD='QX_SUBRESULTANT_RESULTANT_STURM_RATIONAL_BASE_HIGHER_Y_CAD'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'general_cad':False,'general_quantifier_elimination':False,
        'all_x_critical_algebraic_roots_supported':False,
        'generic_y_repeated_factors_solved':False,'all_generic_shared_factors_solved':False,
        'numeric_grid_is_proof':False}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str

def keys(obj,required):
    if type(obj) is not dict or set(obj)!=set(required):raise ValueError('INVALID_KEYS')

def det_by_columns(mat):
    n=len(mat)
    if n==0:return a.ONE
    memo={}
    def go(col,remaining):
        if not remaining:return a.ONE
        key=(col,remaining)
        if key in memo:return memo[key]
        ans=a.ZERO
        for rank,i in enumerate(remaining):
            if mat[i][col]==a.ZERO:continue
            tail=go(col+1,remaining[:rank]+remaining[rank+1:])
            part=a.mul(mat[i][col],tail)
            ans=a.sub(ans,part) if rank%2 else a.add(ans,part)
        memo[key]=ans
        return ans
    return go(0,tuple(range(n)))

def subres_again(p,q):
    m,n=len(p)-1,len(q)-1
    if min(m,n)<1:return []
    out=[]
    for k in range(min(m,n)):
        D=m+n-k-1;num_rows=m+n-2*k
        rows=[]
        for poly,mult in ((p,n-k),(q,m-k)):
            for shift in range(mult-1,-1,-1):
                row=[a.ZERO]*(D+1)
                for exponent,coeff in enumerate(poly):row[D-exponent-shift]=coeff
                rows.append(row)
        coeffs=[]
        for j in range(k+1):
            cols=list(range(num_rows-1))+[D-j]
            coeffs.append(det_by_columns([[row[c] for c in cols] for row in rows]))
        out.append(tuple(coeffs))
    return out

def projected_again(polys,dx,dy):
    factor_set={};ledger=[]
    def take(f):
        if a.degree(f)>0:
            f=a.monic(f);factor_set[tuple(f)]=f
    for poly in polys:
        for co in poly:take(co)
        for bound in dy[:2]:
            if bound is not None:take(a.evaluate_y(poly,bound))
    for bound in dx[:2]:
        if bound is not None:take((-bound,Q(1)))
    pairs=[]
    for i,p in enumerate(polys):
        if len(p)>2:pairs.append(('SELF_DERIVATIVE',i,None,p,a.bivar_derivative(p)))
    for i,j in combinations(range(len(polys)),2):
        if len(polys[i])>1 and len(polys[j])>1:
            pairs.append(('PAIR',i,j,polys[i],polys[j]))
    for kind,i,j,p,q in pairs:
        chain=subres_again(p,q)
        if not chain or chain[0][0]==a.ZERO:
            raise ValueError('GENERIC_ZERO_RESULTANT_NEEDS_OTHER_BRANCH')
        ledger.append({'kind':kind,'first':i,'second':j,
                       'degree_y':[len(p)-1,len(q)-1],
                       'coefficients':[[a.enc(cc) for cc in level] for level in chain]})
        for level in chain:
            for co in level:take(co)
    factors=sorted(factor_set.values(),key=lambda p:(a.degree(p),tuple(p)))
    if len(factors)>70 or sum(a.degree(f) for f in factors)>45:raise ValueError('PROJECTED_SCOPE_OVERFLOW')
    p=a.ONE
    for f in factors:p=a.mul(p,f)
    p=a.squarefree(p)
    if a.degree(p)>20:raise ValueError('PROJECTED_DEGREE_OVERFLOW')
    return factors,p,ledger

def rank_profile_again(polys,x):
    specialized=[a.by_at(p,x) for p in polys]
    pairs=[]
    for i,p in enumerate(specialized):
        q=a.derivative(p)
        if a.degree(p)>0 and a.degree(q)>0:
            pairs.append({'kind':'SELF_DERIVATIVE','first':i,'second':None,
                          'gcd_degree':a.degree(a.gcdp(p,q))})
    for i,j in combinations(range(len(polys)),2):
        p,q=specialized[i],specialized[j]
        if a.degree(p)>0 and a.degree(q)>0:
            pairs.append({'kind':'PAIR','first':i,'second':j,
                          'gcd_degree':a.degree(a.gcdp(p,q))})
    return pairs

def check_row(src,polys,dx,dy,row,kind,x):
    keys(row,('kind','x_sample','fiber_root_squarefree','fiber_root_intervals','fiber_rank_profile','cells'))
    if row['kind']!=kind or row['x_sample']!=str(x):raise ValueError('ALTERED_BASE_ROW')
    vals=[a.by_at(p,x) for p in polys]
    parts=[a.squarefree(p) for p in vals if a.degree(p)>0]
    for b in dy[:2]:
        if b is not None:parts.append((-b,Q(1)))
    p=a.ONE
    for q in parts:p=a.mul(p,q)
    p=a.squarefree(p)
    if not a.typed_equal(row['fiber_root_squarefree'],a.enc(p)):raise ValueError('FALSE_Y_SQUAREFREE')
    intervals=row['fiber_root_intervals']
    if type(intervals) is not list or len(intervals)>14:raise ValueError('BAD_Y_ROOT_LIST')
    B=a.cauchy_bound(p);ivs=[]
    for z in intervals:
        keys(z,('left','right','count'))
        l=a.rat(z['left']);r=a.rat(z['right'])
        if type(z['count']) is not int or z['count']!=1 or not -B<l<r<B or r-l>Q(1,128):raise ValueError('FALSE_Y_BRACKET')
        if ivs and ivs[-1][1]>=l:raise ValueError('OVERLAP_Y_ROOT_BRACKETS')
        if a.count(p,l,r)!=1:raise ValueError('Y_BRACKET_NOT_ONE_ROOT')
        ivs.append((l,r))
    if a.count(p)!=len(ivs):raise ValueError('OMITTED_Y_REAL_ROOT')
    rp=rank_profile_again(polys,x)
    if not a.typed_equal(row['fiber_rank_profile'],rp):raise ValueError('SUBRESULTANT_RANK_FALSE')
    cells=row['cells']
    if type(cells) is not list or len(cells)!=2*len(ivs)+1:raise ValueError('INCOMPLETE_VERTICAL_CELLS')
    for j,c in enumerate(cells):
        if j%2==0:
            keys(c,('kind','y_sample','atom_signs','in_domain','formula_truth'))
            k=j//2;y= -B-1 if k==0 else B+1 if k==len(ivs) else (ivs[k-1][1]+ivs[k][0])/2
            signs=[a.sg(a.at(v,y)) for v in vals]
            expected={'kind':'open_y','y_sample':str(y),'atom_signs':signs,
                      'in_domain':bool(s.contains(x,dx) and s.contains(y,dy)),
                      'formula_truth':s.signs_truth(src,signs)}
        else:
            keys(c,('kind','root_index','atom_signs','in_domain','formula_truth'))
            k=j//2;iv=ivs[k]
            signs=[a.root_sign(p,v,iv) for v in vals]
            l,u,lc,uc=dy
            below=l is None or (a.root_sign(p,(-l,Q(1)),iv)>=0 if lc else a.root_sign(p,(-l,Q(1)),iv)>0)
            above=u is None or (a.root_sign(p,(u,-Q(1)),iv)>=0 if uc else a.root_sign(p,(u,-Q(1)),iv)>0)
            expected={'kind':'algebraic_y_root','root_index':k,'atom_signs':signs,
                      'in_domain':bool(s.contains(x,dx) and below and above),
                      'formula_truth':s.signs_truth(src,signs)}
        if not a.typed_equal(c,expected):raise ValueError(f'FALSE_Y_CELL_{kind}_{j}')
    return len(cells),len(ivs)

def audit(rec):
    keys(rec,('schema','source','source_sha256','method','proof','result','scope_guards'))
    if rec['schema']!=SCHEMA or rec['method']!=METHOD or not a.typed_equal(rec['scope_guards'],GUARDS):raise ValueError('SCHEMA_OR_SCOPE_PROMOTION')
    src=rec['source'];polys,dx,dy=s.parse(src)
    if rec['source_sha256']!=hashlib.sha256(a.canonical(src)).hexdigest():raise ValueError('SOURCE_SHA_MISMATCH')
    proof=rec['proof'];keys(proof,('projection_factors','critical_squarefree','subresultant_ledger','critical_x_roots','x_cells'))
    factors,p,ledger=projected_again(polys,dx,dy)
    if not a.typed_equal(proof['projection_factors'],[a.enc(f) for f in factors]):raise ValueError('FALSE_PROJECTION_FACTORS')
    if not a.typed_equal(proof['critical_squarefree'],a.enc(p)):raise ValueError('FALSE_BASE_POLYNOMIAL')
    if not a.typed_equal(proof['subresultant_ledger'],ledger):raise ValueError('FALSE_SUBRESULTANT_CHAIN')
    xs=proof['critical_x_roots']
    if type(xs) is not list or len(xs)>12:raise ValueError('BASE_ROOT_COUNT_LIMIT')
    ys=[a.rat(v) for v in xs]
    if len(set(ys))!=len(ys) or ys!=sorted(ys):raise ValueError('UNSORTED_BASE_ROOTS')
    if any(a.at(p,x)!=0 for x in ys) or a.count(p)!=len(ys):raise ValueError('INCOMPLETE_BASE_REAL_ROOTS')
    rows=proof['x_cells']
    if type(rows) is not list or len(rows)!=2*len(ys)+1:raise ValueError('INCOMPLETE_BASE_CELLS')
    total=0;roots=0;decisive=None
    for i,row in enumerate(rows):
        k=i//2
        if i%2==0:
            x=Q(0) if not ys else ys[0]-1 if k==0 else ys[-1]+1 if k==len(ys) else (ys[k-1]+ys[k])/2
            kind='open_x'
        else:x=ys[k];kind='rational_critical_x'
        cells,rs=check_row(src,polys,dx,dy,row,kind,x)
        total+=cells;roots+=rs
        if total>390:raise ValueError('EXCESS_BIVARIATE_CELLS')
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                if decisive is None:decisive=[i,j]
    result=rec['result'];keys(result,('quantifier','truth','decisive_cell'))
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    if result['quantifier']!=src['quantifier'] or type(result['truth']) is not bool or result['truth']!=truth or not a.typed_equal(result['decisive_cell'],decisive):
        raise ValueError('FALSE_FINAL_QUANTIFIER')
    return len(ys),roots,total,truth,len(ledger)

def verify(rec):
    try:
        nr,ny,nc,truth,np=audit(rec)
        return Verdict(True,f'PASS | base_critical={nr} fiber_roots={ny} cells={nc} truth={truth} subresultant_pairs={np}')
    except (ValueError,TypeError,KeyError,ArithmeticError,ZeroDivisionError,OverflowError,IndexError,RecursionError,AssertionError,AttributeError) as ex:
        return Verdict(False,'REJECT | '+str(ex))
