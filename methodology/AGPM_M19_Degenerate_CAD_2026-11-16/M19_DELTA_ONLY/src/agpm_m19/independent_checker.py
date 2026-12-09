"""Independent M19 verifier; never imports M19 producer or M18 producer.

Rebuilds coefficient strata, discriminants, Sylvester resultants and generic
shared linear identities from source. Every x root is counted by exact Sturm,
every vertical cell is audited by unchanged M18 independent checker.
"""
from __future__ import annotations
import hashlib
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations
from agpm_m18 import _m16_checker_ref as m, algebra as a, engine as e
from agpm_m18 import independent_checker as old
from agpm_m18.producer_free_json import canonical,strict_typed_equal as typed

SCHEMA='agpm-m19-degenerate-quadratic-cad-receipt-v1'
METHOD='SUBRESULTANT_STRATIFIED_QUADRATIC_VERTICAL_CAD_V1'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
'general_cad':False,'general_quantifier_elimination':False,
'arbitrary_y_degree':False,'all_degeneracies_solved':False,
'falsification_sampling_is_proof':False,'new_math_axioms':False}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str

def project_again(eqs):
    factors={};repeats=[];pairs=[]
    def add(poly):
        if m.degree(poly)>0:
            n=m.monic(poly);factors[tuple(m.dense(n))]=n
    for i,p in enumerate(eqs):
        for coef in p:add(coef)
        if e.generic_degree(p)!=2:continue
        b,aa,c=p
        dd=m.sub(m.mult(aa,aa),m.mult(m.scale(b,Q(4)),c))
        if dd:
            add(dd)
        else:
            v=aa;u=m.scale(c,Q(2))
            if not u:raise ValueError('REPEATED_DISCRIMINANT_HAS_NO_GENERIC_QUADRATIC')
            # Independent coefficient test for 4 c P = (2 cy + a)^2.
            lhs=[m.scale(m.mult(c,z),Q(4)) for z in p]
            rhs=[m.mult(v,v),m.scale(m.mult(v,u),Q(2)),m.mult(u,u)]
            if not all(m.sub(x,y)=={} for x,y in zip(lhs,rhs)):
                raise ValueError('REPEATED_FACTOR_IDENTITY_FALSE')
            repeats.append({'equation':i,'kind':'GENERIC_REPEATED_QUADRATIC',
                            'factor_v':m.dense(v),'factor_u':m.dense(u)})
    for i,j in combinations(range(len(eqs)),2):
        p,z=eqs[i],eqs[j]
        dp,dq=e.generic_degree(p),e.generic_degree(z)
        if dp<1 or dq<1:continue
        r=a.resultant(p,z)
        if r:
            add(r)
            continue
        minors=[m.sub(m.mult(p[u],z[v]),m.mult(p[v],z[u]))
                for u,v in ((0,1),(0,2),(1,2))]
        if not any(minors):
            kind='GENERIC_PROPORTIONAL';v=u=None
        elif dp==dq==2:
            # First-order subresultants of Sylvester elimination.
            u=m.sub(m.mult(z[2],p[1]),m.mult(p[2],z[1]))
            v=m.sub(m.mult(z[2],p[0]),m.mult(p[2],z[0]))
            kind='QUADRATIC_SHARED_LINEAR'
        elif dp==1 and dq==2:
            v,u=p[0],p[1];kind='LINEAR_QUADRATIC_SHARED'
        elif dp==2 and dq==1:
            v,u=z[0],z[1];kind='QUADRATIC_LINEAR_SHARED'
        else:raise ValueError('ZERO_RESULTANT_INCONSISTENT_WITH_GENERIC_DEGREES')
        if kind!='GENERIC_PROPORTIONAL':
            if not u:raise ValueError('SHARED_LINEAR_LEADING_ZERO')
            for poly in (p,z):
                b,c,d=poly
                vv=m.mult(v,v);uu=m.mult(u,u)
                residue=m.add(m.add(m.mult(b,uu),m.scale(m.mult(c,m.mult(u,v)),Q(-1))),m.mult(d,vv))
                if residue:raise ValueError('SHARED_FACTOR_DOES_NOT_DIVIDE')
            add(u);add(v)
        pairs.append({'first':i,'second':j,'kind':kind,
                      'factor_v':m.dense(v) if v is not None else None,
                      'factor_u':m.dense(u) if u is not None else None})
    ordering=sorted(factors.values(),key=lambda p:(m.degree(p),tuple(m.dense(p))))
    if len(ordering)>80 or sum(m.degree(f) for f in ordering)>42:
        raise ValueError('PROJECTION_BUDGET')
    whole={0:Q(1)}
    for f in ordering:whole=m.mult(whole,f)
    critical=m.sf(whole)
    if m.degree(critical)>30:raise ValueError('SQUAREFREE_PROJECTION_BUDGET')
    return [m.dense(f) for f in ordering],m.dense(critical),critical,{'repeated_discriminants':repeats,'shared_resultants':pairs}

def check_core(rec):
    e.strict(rec,('schema','source','source_sha256','method','proof','result','scope_guards'))
    if rec['schema']!=SCHEMA or rec['method']!=METHOD:raise ValueError('WRONG_M19_SCHEMA_OR_METHOD')
    if not typed(rec['scope_guards'],GUARDS):raise ValueError('SCOPE_PROMOTION')
    src=rec['source']
    atoms,eqs,dx,dy=e.read_source(src)
    if rec['source_sha256']!=hashlib.sha256(canonical(src)).hexdigest():raise ValueError('SOURCE_SHA_MISMATCH')
    P=rec['proof']
    e.strict(P,('projection_factors','critical_squarefree','root_bound','x_root_intervals','degeneracy_ledger','x_cells'))
    factors,word,critical,degeneracies=project_again(eqs)
    if not typed(P['projection_factors'],factors):raise ValueError('FALSE_PROJECTION_FACTORS')
    if not typed(P['critical_squarefree'],word):raise ValueError('FALSE_SQUAREFREE_POLY')
    if not typed(P['degeneracy_ledger'],degeneracies):raise ValueError('FALSIFIED_DEGENERACY_LEDGER')
    B=m.bound(critical)
    if P['root_bound']!=str(B):raise ValueError('ROOT_BOUND_MISMATCH')
    intervals=[]
    for r in P['x_root_intervals']:
        e.strict(r,('left','right','count'))
        left,right=old.q(r['left']),old.q(r['right'])
        if type(r['count']) is not int or r['count']!=1:
            raise ValueError('ROOT_COUNT_TYPE_OR_VALUE')
        if not -B<left<right<B or right-left>Q(1,256):
            raise ValueError('INVALID_BASE_ROOT_INTERVAL')
        if intervals and left<=intervals[-1][1]:raise ValueError('BASE_INTERVALS_OVERLAP')
        if a.root_count(critical,left,right)!=1:raise ValueError('FALSE_ISOLATED_BASE_ROOT')
        intervals.append((left,right))
    if len(intervals)>16 or a.root_count(critical,-B,B)!=len(intervals):
        raise ValueError('OMITTED_OR_EXTRA_BASE_ROOTS')
    rows=P['x_cells']
    if type(rows) is not list or len(rows)!=2*len(intervals)+1:raise ValueError('INCOMPLETE_BASE_CELLS')
    cells=0;decisive=None
    for i,row in enumerate(rows):
        if i%2==0:
            j=i//2
            xval=(-B-Q(1)) if j==0 else ((B+Q(1)) if j==len(intervals) else (intervals[j-1][1]+intervals[j][0])/2)
            x=e.XPoint(critical,None,xval)
            if row.get('kind')!='open_x' or row.get('x_root_index') is not None or row.get('x_sample')!=str(xval):
                raise ValueError('INVALID_OPEN_BASE_SAMPLE')
        else:
            j=i//2;x=e.XPoint(critical,intervals[j],None)
            if row.get('kind')!='algebraic_x_section' or type(row.get('x_root_index')) is not int or row['x_root_index']!=j or row.get('x_sample') is not None:
                raise ValueError('INVALID_ALGEBRAIC_BASE_SECTION')
        cells+=old.check_y_lift(row,x,eqs,dx,dy,src)
        if cells>850:raise ValueError('TOO_MANY_CELLS')
        for k,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if src['quantifier']=='EXISTS' else not c['formula_truth']):
                if decisive is None:decisive=[i,k]
    result=rec['result']
    e.strict(result,('quantifier','truth','decisive_cell'))
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    if result['quantifier']!=src['quantifier'] or type(result['truth']) is not bool or result['truth']!=truth or not typed(result['decisive_cell'],decisive):
        raise ValueError('FALSE_GLOBAL_QUANTIFIER_CLAIM')
    return len(intervals),cells,truth,len(degeneracies['repeated_discriminants']),len(degeneracies['shared_resultants'])

def verify(rec):
    try:
        roots,cells,truth,r,s=check_core(rec)
        return Verdict(True,f'PASS | base_roots={roots} bivariate_cells={cells} truth={truth} repeated={r} shared={s}')
    except (ValueError,a.Incomplete,TypeError,KeyError,ArithmeticError,ZeroDivisionError,OverflowError,IndexError,RecursionError,AttributeError,AssertionError) as exc:
        return Verdict(False,'REJECT | '+str(exc))
