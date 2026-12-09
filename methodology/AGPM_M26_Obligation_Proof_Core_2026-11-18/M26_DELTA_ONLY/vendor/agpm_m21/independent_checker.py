"""M21 fail-closed independent checker.

NO imports of agpm_m21.producer or agpm_m20.producer/projection.
Re-derives M20 subresultant projection via pinned independent M20 checker,
then independently audits quadratic-algebraic x sections, y Sturm root count,
all signs, boundary semantics and global quantifier truth.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib
from agpm_m20 import algebra as a,source as s,independent_checker as old
from .quad_field import Quadratic,ONE,ZERO,rational_square

SCHEMA='agpm-m21-quadratic-algebraic-base-higher-fiber-cad-receipt-v1'
METHOD='QUADRATIC_FIELD_STURM_HIGHER_FIBER_WITH_PINNED_M20_FALLBACK'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
'general_cad':False,'general_quantifier_elimination':False,'all_algebraic_base_degrees':False,
'generic_high_y_shared_factors':False,'all_degeneracies_solved':False,
'numeric_sampling_is_proof':False}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str

def rank_again(f,polys):
    out=[]
    for i,p in enumerate(polys):
        if f.degree(p)>0 and f.degree(f.deriv(p))>0:
            out.append({'kind':'SELF_DERIVATIVE','first':i,'second':None,'gcd_degree':f.degree(f.gcd(p,f.deriv(p)))})
    for i in range(len(polys)):
        for j in range(i+1,len(polys)):
            if min(f.degree(polys[i]),f.degree(polys[j]))>0:
                out.append({'kind':'PAIR','first':i,'second':j,'gcd_degree':f.degree(f.gcd(polys[i],polys[j]))})
    return out

def check_quad_row(src,polys,dx,dy,section,receipt):
    old.keys(receipt,('kind','x_sample','fiber_root_squarefree','fiber_root_bound',
                    'fiber_root_intervals','fiber_rank_profile','cells'))
    if receipt['kind']!='quadratic_critical_x' or receipt['x_sample'] is not None:
        raise ValueError('UNSUPPORTED_ALGEBRAIC_ROW_KIND')
    bracket=(a.rat(section['left']),a.rat(section['right']))
    f=Quadratic(a.read_poly(section['minpoly']),bracket)
    vals=[f.from_source(v) for v in polys]
    parts=[f.squarefree(v) for v in vals if f.degree(v)>0]
    for bd in dy[:2]:
        if bd is not None:parts.append((f.rat(-bd),ONE))
    product=(ONE,)
    for z in parts:product=f.mulp(product,z)
    P=f.squarefree(product)
    if not a.typed_equal(receipt['fiber_root_squarefree'],f.encode_poly(P)):
        raise ValueError('INCORRECT_SPECIALIZED_SQUAREFREE_POLYNOMIAL')
    B=f.bound(P)
    if receipt['fiber_root_bound']!=str(B):raise ValueError('UNSOUND_Y_ROOT_BOUND')
    claimed=receipt['fiber_root_intervals']
    if type(claimed) is not list or len(claimed)>14:raise ValueError('Y_ROOT_CAP')
    intervals=[]
    for r in claimed:
        old.keys(r,('left','right','count'))
        l=a.rat(r['left']);u=a.rat(r['right'])
        if type(r['count']) is not int or r['count']!=1 or not -B<l<u<B or u-l>Q(1,64):raise ValueError('INVALID_Y_ALGEBRAIC_BRACKET')
        if intervals and intervals[-1][1]>=l:raise ValueError('Y_ROOT_BRACKETS_OVERLAP')
        if f.count(P,l,u)!=1:raise ValueError('Y_BRACKET_NOT_ONE_ROOT')
        intervals.append((l,u))
    if f.count(P,-B,B)!=len(intervals):raise ValueError('MISSING_OR_EXTRA_SPECIALIZED_Y_ROOT')
    if not a.typed_equal(receipt['fiber_rank_profile'],rank_again(f,vals)):
        raise ValueError('FALSE_SPECIALIZED_GCD_RANK')
    xvec=f.from_x_poly((Q(0),Q(1)))
    def x_domain():
        lo,hi,lc,uc=dx
        below=lo is None or ((f.sign(f.sub(xvec,f.rat(lo)))>=0) if lc else f.sign(f.sub(xvec,f.rat(lo)))>0)
        above=hi is None or ((f.sign(f.sub(f.rat(hi),xvec))>=0) if uc else f.sign(f.sub(f.rat(hi),xvec))>0)
        return below and above
    inx=x_domain()
    cells=receipt['cells']
    if type(cells) is not list or len(cells)!=2*len(intervals)+1:
        raise ValueError('MISSING_VERTICAL_CELLS')
    for idx,row in enumerate(cells):
        if idx%2==0:
            old.keys(row,('kind','y_sample','atom_signs','in_domain','formula_truth'))
            k=idx//2
            y=-B-Q(1) if k==0 else B+Q(1) if k==len(intervals) else (intervals[k-1][1]+intervals[k][0])/2
            signs=[f.sign(f.at(v,y)) for v in vals]
            expected={'kind':'open_y','y_sample':str(y),'atom_signs':signs,
                'in_domain':bool(inx and s.contains(y,dy)),'formula_truth':s.signs_truth(src,signs)}
        else:
            old.keys(row,('kind','root_index','atom_signs','in_domain','formula_truth'))
            k=idx//2;iv=intervals[k]
            signs=[f.root_sign(P,v,iv) for v in vals]
            lo,hi,lc,uc=dy
            below=lo is None or ((f.root_sign(P,(f.rat(-lo),ONE),iv)>=0) if lc else f.root_sign(P,(f.rat(-lo),ONE),iv)>0)
            above=hi is None or ((f.root_sign(P,(f.rat(hi),f.rat(-Q(1))),iv)>=0) if uc else f.root_sign(P,(f.rat(hi),f.rat(-Q(1))),iv)>0)
            expected={'kind':'algebraic_y_root','root_index':k,'atom_signs':signs,
                'in_domain':bool(inx and below and above),'formula_truth':s.signs_truth(src,signs)}
        if not a.typed_equal(row,expected):raise ValueError(f'FALSE_SPECIALIZED_Y_CELL_{idx}')
    return len(intervals),len(cells)

def audit(rec):
    old.keys(rec,('schema','source','source_sha256','method','route','proof','result','scope_guards'))
    if rec['schema']!=SCHEMA or rec['method']!=METHOD or not a.typed_equal(rec['scope_guards'],GUARDS):
        raise ValueError('SCHEMA_OR_SCOPE_PROMOTION')
    src=rec['source'];polys,dx,dy=s.parse(src)
    if rec['source_sha256']!=hashlib.sha256(a.canonical(src)).hexdigest():raise ValueError('SOURCE_SHA_MISMATCH')
    result=rec['result'];old.keys(result,('quantifier','truth','decisive_cell'))
    if rec['route']=='M20_NATIVE':
        old.keys(rec['proof'],('m20_receipt',))
        historical=rec['proof']['m20_receipt']
        if not old.verify(historical).accepted:raise ValueError('NATIVE_M20_RECEIPT_REJECTED')
        if not a.typed_equal(historical['source'],src) or not a.typed_equal(historical['result'],result):
            raise ValueError('M20_REPLAY_RESULT_OR_SOURCE_MISMATCH')
        return 'M20_NATIVE',0,0,0,result['truth']
    if rec['route']!='ALGEBRAIC_LIFT':raise ValueError('UNKNOWN_CERTIFICATE_ROUTE')
    proof=rec['proof']
    old.keys(proof,('projection_factors','critical_squarefree','subresultant_ledger','critical_x_roots','x_cells'))
    factors,p,ledger=old.projected_again(polys,dx,dy)
    if not a.typed_equal(proof['projection_factors'],[a.enc(x) for x in factors]) or not a.typed_equal(proof['critical_squarefree'],a.enc(p)) or not a.typed_equal(proof['subresultant_ledger'],ledger):
        raise ValueError('INCORRECT_M20_PROJECTED_CHAIN')
    rs=proof['critical_x_roots']
    if type(rs) is not list or len(rs)>12:raise ValueError('INVALID_X_ROOT_LIST')
    brackets=[];num_q=0
    for z in rs:
        if type(z) is not dict or z.get('kind') not in ('rational','quadratic'):
            raise ValueError('INVALID_X_ROOT_DESCRIPTOR')
        old.keys(z,('kind','left','right','value') if z['kind']=='rational' else ('kind','left','right','minpoly'))
        l=a.rat(z['left']);r=a.rat(z['right'])
        if not l<r or r-l>Q(1,256) or a.at(p,l)==0 or a.at(p,r)==0 or a.count(p,l,r)!=1:
            raise ValueError('INVALID_X_ROOT_BRACKET')
        if brackets and brackets[-1][1]>=l:raise ValueError('OVERLAPPING_X_ROOTS')
        if z['kind']=='rational':
            val=a.rat(z['value'])
            if not l<val<r or a.at(p,val)!=0:raise ValueError('FALSE_RATIONAL_X_ROOT')
        else:
            q=a.read_poly(z['minpoly'])
            if a.degree(q)!=2 or q!=a.monic(q):raise ValueError('FALSE_X_MINIMAL_POLYNOMIAL')
            field=Quadratic(q,(l,r))
            if a.divmodp(p,q)[1]!=a.ZERO:raise ValueError('X_MINPOLY_NOT_FACTOR_OF_PROJECTION')
            num_q+=1
        brackets.append((l,r))
    if num_q==0 or a.count(p)!=len(brackets):raise ValueError('INCOMPLETE_CRITICAL_BASE_ROOTS')
    rows=proof['x_cells']
    if type(rows) is not list or len(rows)!=2*len(brackets)+1:raise ValueError('INCOMPLETE_BASE_LIFT')
    total=0;nr=0;decisive=None
    for i,row in enumerate(rows):
        k=i//2
        if i%2==0:
            x=Q(0) if not brackets else brackets[0][0]-Q(1) if k==0 else brackets[-1][1]+Q(1) if k==len(brackets) else (brackets[k-1][1]+brackets[k][0])/2
            if not old.keys:raise AssertionError('no checker')
            cells,roots=old.check_row(src,polys,dx,dy,row,'open_x',x)
        else:
            z=rs[k]
            if z['kind']=='rational':
                cells,roots=old.check_row(src,polys,dx,dy,row,'rational_critical_x',a.rat(z['value']))
            else:
                roots,cells=check_quad_row(src,polys,dx,dy,z,row)
        total+=cells;nr+=roots
        if total>390:raise ValueError('M21_GEOMETRY_CELL_BUDGET')
        for j,v in enumerate(row['cells']):
            if v['in_domain'] and (v['formula_truth'] if src['quantifier']=='EXISTS' else not v['formula_truth']):
                if decisive is None:decisive=[i,j]
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    if result['quantifier']!=src['quantifier'] or type(result['truth']) is not bool or result['truth']!=truth or not a.typed_equal(result['decisive_cell'],decisive):
        raise ValueError('FALSE_GLOBAL_VERDICT')
    return 'ALGEBRAIC_LIFT',num_q,nr,total,truth

def verify(rec):
    try:
        route,nx,ny,nc,truth=audit(rec)
        return Verdict(True,f'PASS | route={route} algebraic_x={nx} vertical_roots={ny} cells={nc} truth={truth}')
    except (ValueError,TypeError,KeyError,ArithmeticError,OverflowError,IndexError,RecursionError,ZeroDivisionError,AssertionError,AttributeError) as e:
        return Verdict(False,'REJECT | '+str(e))
