"""Independent M22 receipt checker; NEVER imports agpm_m22.producer.

Reconstructs every factor identity, subresultant chain, all x/y real-root
counts and each truth cell. Shared audited elementary Q[x] / K[y] arithmetic
is not a Lean/Coq kernel and its mathematical lemmas remain audit obligations.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations
from agpm_m20 import algebra as a,source as s,independent_checker as c20
from agpm_m21 import independent_checker as c21
from .field import RealAlgebraicField
from . import factors as fac
import hashlib

SCHEMA='agpm-m22-algebraic-factor-normalized-cad-v1'
METHOD='EXACT_FACTOR_WITNESS_MODPRIME_ALGEBRAIC_STURM_SUBRESULTANT'
GUARDS={'general_cad':False,'multivariate_qe':False,'rh_proved':False,'grh_proved':False,'bsd_proved':False,
        'lean_coq_checked':False,'numeric_sampling_is_proof':False,
        'arbitrary_generic_factorization':False,'all_algebraic_fields_supported':False}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str


def _poly_rank(field,vals):
    result=[]
    for i,p in enumerate(vals):
        if field.deg(p)>0 and field.deg(field.deriv(p))>0:
            result.append({'kind':'SELF_DERIVATIVE','first':i,'second':None,
                            'gcd_degree':field.deg(field.gcd(p,field.deriv(p)))})
    for i,j in combinations(range(len(vals)),2):
        if min(field.deg(vals[i]),field.deg(vals[j]))>0:
            result.append({'kind':'PAIR','first':i,'second':j,
                           'gcd_degree':field.deg(field.gcd(vals[i],vals[j]))})
    return result


def _check_algebraic_row(src,polys,dx,dy,descriptor,row):
    c20.keys(row,('kind','x_sample','fiber_root_squarefree','fiber_root_bound',
                'fiber_root_intervals','fiber_rank_profile','cells'))
    if row['kind']!='algebraic_critical_x' or row['x_sample'] is not None:
        raise ValueError('WRONG_ALGEBRAIC_ROW_TYPE')
    l=a.rat(descriptor['left']);u=a.rat(descriptor['right'])
    field=RealAlgebraicField(a.read_poly(descriptor['minpoly']),(l,u),descriptor['mod_irred_prime'])
    vals=[field.from_bivar(p) for p in polys]
    parts=[field.squarefree(v) for v in vals if field.deg(v)>0]
    for bd in dy[:2]:
        if bd is not None:parts.append((field.scalar(-bd),field.one))
    product=(field.one,)
    for v in parts:product=field.pmul(product,v)
    P=field.squarefree(product)
    if field.deg(P)>16:raise ValueError('Y_PROJECTION_DEGREE_CAP')
    if not a.typed_equal(row['fiber_root_squarefree'],field.encpoly(P)):
        raise ValueError('BAD_FIBER_SQUAREFREE_POLYNOMIAL')
    B=field.bound(P)
    if row['fiber_root_bound']!=str(B):raise ValueError('BAD_FIBER_ROOT_BOUND')
    blocks=row['fiber_root_intervals']
    if type(blocks) is not list or len(blocks)>16:raise ValueError('FIBER_ROOT_CAP')
    ivs=[]
    for item in blocks:
        c20.keys(item,('left','right','count'))
        ll=a.rat(item['left']);rr=a.rat(item['right'])
        if type(item['count']) is not int or item['count']!=1 or not -B<ll<rr<B or rr-ll>Q(1,64):
            raise ValueError('BAD_ALGEBRAIC_FIBER_BRACKET')
        if ivs and ivs[-1][1]>=ll:raise ValueError('OVERLAPPING_Y_BRACKETS')
        if field.count(P,ll,rr)!=1:raise ValueError('FALSE_FIBER_ROOT_COUNT')
        ivs.append((ll,rr))
    if field.count(P,-B,B)!=len(ivs):raise ValueError('MISSING_OR_EXTRA_Y_ROOTS')
    if not a.typed_equal(row['fiber_rank_profile'],_poly_rank(field,vals)):
        raise ValueError('FALSE_SPECIALIZED_GCD_PROFILE')
    x=field.from_x((Q(0),Q(1)))
    lo,hi,lc,uc=dx
    left=lo is None or (field.sign(field.sub(x,field.scalar(lo)))>=0 if lc else field.sign(field.sub(x,field.scalar(lo)))>0)
    right=hi is None or (field.sign(field.sub(field.scalar(hi),x))>=0 if uc else field.sign(field.sub(field.scalar(hi),x))>0)
    inx=left and right
    cells=row['cells']
    if type(cells) is not list or len(cells)!=2*len(ivs)+1:raise ValueError('INCOMPLETE_FIBER_CELL_PARTITION')
    for j,v in enumerate(cells):
        if j%2==0:
            c20.keys(v,('kind','y_sample','atom_signs','in_domain','formula_truth'))
            k=j//2
            y=-B-1 if k==0 else B+1 if k==len(ivs) else (ivs[k-1][1]+ivs[k][0])/2
            signs=[field.sign(field.peval(p,y)) for p in vals]
            expected={'kind':'open_y','y_sample':str(y),'atom_signs':signs,
                      'in_domain':bool(inx and s.contains(y,dy)),
                      'formula_truth':s.signs_truth(src,signs)}
        else:
            c20.keys(v,('kind','root_index','atom_signs','in_domain','formula_truth'))
            k=j//2;ll,rr=ivs[k]
            signs=[field.root_sign(P,p,(ll,rr)) for p in vals]
            ylo,yhi,ylc,yuc=dy
            below=ylo is None or ((field.root_sign(P,(field.scalar(-ylo),field.one),(ll,rr))>=0) if ylc else field.root_sign(P,(field.scalar(-ylo),field.one),(ll,rr))>0)
            above=yhi is None or ((field.root_sign(P,(field.scalar(yhi),field.scalar(-1)),(ll,rr))>=0) if yuc else field.root_sign(P,(field.scalar(yhi),field.scalar(-1)),(ll,rr))>0)
            expected={'kind':'algebraic_y_root','root_index':k,'atom_signs':signs,
                      'in_domain':bool(inx and below and above),'formula_truth':s.signs_truth(src,signs)}
        if not a.typed_equal(v,expected):raise ValueError(f'FALSIFIED_Y_CELL_{j}')
    return len(ivs),len(cells)


def audit(rec):
    c20.keys(rec,('schema','source','source_sha256','route','proof','result','method','scope_guards'))
    if rec['schema']!=SCHEMA or rec['method']!=METHOD or not a.typed_equal(rec['scope_guards'],GUARDS):
        raise ValueError('WRONG_SCHEMA_OR_SCOPE')
    src=rec['source'];polys,dx,dy=s.parse(src)
    if rec['source_sha256']!=hashlib.sha256(a.canonical(src)).hexdigest():
        raise ValueError('UNTRUSTED_SOURCE_HASH')
    result=rec['result'];c20.keys(result,('quantifier','truth','decisive_cell'))
    if type(result['truth']) is not bool:raise ValueError('UNSAFE_TRUTH_TYPE')
    if rec['route']=='M21_NATIVE':
        c20.keys(rec['proof'],('m21_receipt',))
        original=rec['proof']['m21_receipt']
        if not c21.verify(original).accepted:raise ValueError('PARENT_M21_REPLAY_FAILED')
        if not a.typed_equal(original['source'],src) or not a.typed_equal(original['result'],result):
            raise ValueError('PARENT_SOURCE_OR_VERDICT_MISMATCH')
        return 'M21_NATIVE',0,0,0,result['truth']
    if rec['route']!='NORMALIZED_LIFT':raise ValueError('UNSUPPORTED_M22_ROUTE')
    proof=rec['proof']
    c20.keys(proof,('factor_witness','reduced_factors','projection_factors','critical_squarefree',
                   'subresultant_chain','critical_x_roots','x_cells'))
    # Exact source polynomial identity is a *logical prerequisite*; a mere
    # claim that two equations share roots is not acceptable.
    distinct=fac.witness(polys,proof['factor_witness'])
    if not a.typed_equal(proof['reduced_factors'],[[a.enc(c) for c in p] for p in distinct]):
        raise ValueError('BAD_DISTINCT_FACTOR_SUPPORT')
    try:
        fs,critical,chain=c20.projected_again(distinct,dx,dy)
    except ValueError as e:raise ValueError('UNRESOLVED_REDUCED_PROJECTION: '+str(e))
    if not a.typed_equal(proof['projection_factors'],[a.enc(p) for p in fs]) or not a.typed_equal(proof['critical_squarefree'],a.enc(critical)) or not a.typed_equal(proof['subresultant_chain'],chain):
        raise ValueError('ALTERED_DETERMINANTAL_SUBRESULTANT_CHAIN')
    rs=proof['critical_x_roots']
    if type(rs) is not list or len(rs)>13:raise ValueError('BASE_ROOT_BUDGET')
    intervals=[];num_a=0
    for root in rs:
        if type(root) is not dict:raise ValueError('BAD_ROOT_DESCRIPTOR')
        k=root.get('kind')
        needed=('kind','left','right','count','value') if k=='rational' else ('kind','left','right','count','minpoly','mod_irred_prime')
        c20.keys(root,needed)
        left=a.rat(root['left']);right=a.rat(root['right'])
        if type(root['count']) is not int or root['count']!=1 or not left<right or right-left>Q(1,512):
            raise ValueError('BAD_CRITICAL_BRACKET')
        if intervals and intervals[-1][1]>=left:raise ValueError('UNSORTED_X_INTERVALS')
        if a.at(critical,left)==0 or a.at(critical,right)==0 or a.count(critical,left,right)!=1:
            raise ValueError('FALSE_STURM_X_ISOLATION')
        if k=='rational':
            rat=a.rat(root['value'])
            if not left<rat<right or a.at(critical,rat)!=0:raise ValueError('FALSE_RATIONAL_ROOT')
        elif k=='algebraic':
            q=a.read_poly(root['minpoly'])
            if q!=a.monic(q) or a.degree(q) not in (2,3,4):raise ValueError('INVALID_MINPOLY')
            RealAlgebraicField(q,(left,right),root['mod_irred_prime'])
            if a.divmodp(critical,q)[1]!=a.ZERO:raise ValueError('MINPOLY_NOT_CRITICAL_FACTOR')
            num_a+=1
        else:raise ValueError('UNKNOWN_X_ROOT_KIND')
        intervals.append((left,right))
    if a.count(critical)!=len(intervals):raise ValueError('INCOMPLETE_CRITICAL_ROOT_LIST')
    rows=proof['x_cells']
    if type(rows) is not list or len(rows)!=2*len(rs)+1:raise ValueError('INCOMPLETE_X_CELLS')
    total=0;ny=0;decisive=None
    for i,row in enumerate(rows):
        k=i//2
        if i%2==0:
            x=Q(0) if not intervals else intervals[0][0]-1 if k==0 else intervals[-1][1]+1 if k==len(intervals) else (intervals[k-1][1]+intervals[k][0])/2
            nc,nr=c20.check_row(src,polys,dx,dy,row,'open_x',x)
        else:
            root=rs[k]
            if root['kind']=='rational':nc,nr=c20.check_row(src,polys,dx,dy,row,'rational_critical_x',a.rat(root['value']))
            else:nr,nc=_check_algebraic_row(src,polys,dx,dy,root,row)
        total+=nc;ny+=nr
        if total>520:raise ValueError('BIVARIATE_CELL_BUDGET')
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                if decisive is None:decisive=[i,j]
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    if result['quantifier']!=src['quantifier'] or result['truth']!=truth or not a.typed_equal(result['decisive_cell'],decisive):
        raise ValueError('FALSE_FINAL_QUANTIFIED_TRUTH')
    return 'NORMALIZED_LIFT',num_a,ny,total,truth


def verify(rec):
    try:
        route,nx,ny,ncells,truth=audit(rec)
        return Verdict(True,f'PASS | route={route} new_algebraic_x={nx} vertical_roots={ny} cells={ncells} truth={truth}')
    except (ValueError,TypeError,KeyError,ArithmeticError,IndexError,OverflowError,RecursionError,ZeroDivisionError,AssertionError,AttributeError) as e:
        return Verdict(False,'REJECT | '+str(e))
