"""M18 independent receipt verifier; never imports producer or engine.build/lift.

Reconstructs projected critical polynomials and all cell truth values from
original source.  Uses a distinct verification path: **does not regenerate**
root groups or root isolators; checks exhaustive root membership by exact
Sturm-derived ranks, compares coincident roots algebraically, checks every
sample's strict location and every source predicate. Sparse Q arithmetic and
sign-at-algebraic-base use shared audited low-level routines; not Lean/Coq.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path
import json,hashlib
from . import _m16_checker_ref as m, algebra as a, engine as e
from .producer_free_json import strict_typed_equal as eq,canonical

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str


def q(v):return m.rat(v,False)

def projection_check(eqs,receipt_factors,receipt_whole):
    # Independent caller (not via producer): rederive the finite projection set.
    candidates=[]
    for p in eqs:
        for v in p:
            if m.degree(v)>0:candidates.append(v)
        if e.generic_degree(p)==2:
            disc=m.sub(m.mult(p[1],p[1]),m.scale(m.mult(p[0],p[2]),Q(4)))
            if not disc:raise a.Incomplete('DEGENERATE_GENERIC_DISCRIMINANT')
            if m.degree(disc)>0:candidates.append(disc)
    from itertools import combinations
    for p,z in combinations(eqs,2):
        if e.generic_degree(p)<1 or e.generic_degree(z)<1 or e.scalar_multiple(p,z):continue
        r=a.resultant(p,z)
        if not r:raise a.Incomplete('DEGENERATE_GENERIC_RESULTANT')
        if m.degree(r)>0:candidates.append(r)
    words={tuple(m.dense(m.monic(p))) for p in candidates}
    factors=sorted((m.from_dense_unbounded(w) for w in words),key=lambda p:(m.degree(p),tuple(m.dense(p))))
    if len(factors)>80 or sum(m.degree(p) for p in factors)>42:raise ValueError('PROJECTION_RESOURCE_CAP')
    product={0:Q(1)}
    for p in factors:product=m.mult(product,p)
    whole=m.sf(product)
    if m.degree(whole)>30:raise ValueError('TOTAL_PROJECTION_DEGREE_CAP')
    if not eq(receipt_factors,[m.dense(p) for p in factors]):raise ValueError('FALSY_PROJECTION_FACTORS')
    if not eq(receipt_whole,m.dense(whole)):raise ValueError('FALSY_SQUAREFREE_PRODUCT')
    return whole


def local_shared_root(p,z,x,rank_p,rank_z,bp,bz):
    """The two isolated y roots are equal iff a certified linear common
    factor evaluates to zero at the x-section (or proportional specializes)."""
    L=e.shared_linear(p,z,x)
    if L is None:return False
    if L=='PROPORTIONAL':return rank_p==rank_z
    u,v=L[1],L[0]
    # No endpoint may itself be the shared root, as every isolator is open.
    l,r=bp
    t1=x.sign(m.add(v,m.scale(u,l)))
    t2=x.sign(m.add(v,m.scale(u,r)))
    t3=x.sign(m.add(v,m.scale(u,bz[0])))
    t4=x.sign(m.add(v,m.scale(u,bz[1])))
    if 0 in (t1,t2,t3,t4):raise ValueError('COMMON_ROOT_ISOLATOR_ENDPOINT')
    return t1*t2<0 and t3*t4<0


def check_y_lift(row,x,eqs,dx,dy,src):
    e.strict(row,('kind','x_root_index','x_sample','y_roots','cells'))
    ys=row['y_roots']
    if type(ys) is not list or len(ys)>16:raise ValueError('TOO_MANY_Y_ROOT_GROUPS')
    nroots=[e.y_total(z,x) for z in eqs]
    occupied={};regions=[]
    for gi,grp in enumerate(ys):
        e.strict(grp,('members','left','right'))
        l,r=q(grp['left']),q(grp['right'])
        if not l<r:raise ValueError('Y_INTERVAL_BACKWARDS')
        if r-l>Q(1,64):raise ValueError('Y_ROOT_INTERVAL_TOO_WIDE')
        if regions and l<=regions[-1][1]:raise ValueError('OVERLAPPING_DISTINCT_Y_ROOT_GROUPS')
        members=grp['members']
        if type(members) is not list or not members or len(members)>len(eqs):raise ValueError('Y_GROUP_MEMBERS')
        if not eq(members,sorted(members)):raise ValueError('Y_GROUP_MEMBER_ORDER')
        for pair in members:
            if type(pair) is not list or len(pair)!=2 or any(type(t) is not int for t in pair):
                raise ValueError('ROOT_MEMBER_INDEX_TYPE')
            i,k=pair
            if not (0<=i<len(eqs) and 0<=k<nroots[i]):raise ValueError('INVALID_Y_ROOT_ID')
            if (i,k) in occupied or any(t[0]==i for t in members if t is not pair):
                raise ValueError('DUPLICATED_Y_ROOT_MEMBERSHIP')
            if e.y_interval_count(eqs[i],x,l,r)!=1:
                raise ValueError('ASSERTED_ROOT_NOT_IN_INTERVAL')
            if e.y_count_less(eqs[i],x,l)!=k or e.y_count_less(eqs[i],x,r)!=k+1:
                raise ValueError('ROOT_ORDINAL_MISMATCH')
            occupied[(i,k)]=gi
        for ai in range(len(members)):
            for bi in range(ai+1,len(members)):
                ia,ka=members[ai];ib,kb=members[bi]
                if not local_shared_root(eqs[ia],eqs[ib],x,ka,kb,(l,r),(l,r)):
                    raise ValueError('FALSE_SHARED_ROOT_GROUP')
        regions.append((l,r))
    for i,n in enumerate(nroots):
        if {k for j,k in occupied if j==i}!=set(range(n)):
            raise ValueError('OMITTED_OR_ADDED_FIBER_ROOT')
    cells=row['cells']
    if type(cells) is not list or len(cells)!=2*len(regions)+1:raise ValueError('INCOMPLETE_VERTICAL_CAD')
    inside_x=e.x_in_domain(x,dx)
    for pos,cell in enumerate(cells):
        if pos%2==0:
            e.strict(cell,('kind','y_sample','equation_signs','in_domain','formula_truth'))
            if cell['kind']!='open_y':raise ValueError('EXPECTED_OPEN_Y')
            y=q(cell['y_sample'])
            left=regions[pos//2-1][1] if pos//2 else None
            right=regions[pos//2][0] if pos//2<len(regions) else None
            if left is not None and y<=left or right is not None and y>=right:
                raise ValueError('Y_SAMPLE_NOT_INSIDE_OPEN_GAP')
            signs=[x.value(z,y) for z in eqs]
            for i,z in enumerate(eqs):
                if signs[i]==0 and nroots[i]!=0:
                    raise ValueError('OPEN_Y_SAMPLE_ON_ROOT')
        else:
            e.strict(cell,('kind','root_group','equation_signs','in_domain','formula_truth'))
            k=pos//2
            if cell['kind']!='section_y' or type(cell['root_group']) is not int or cell['root_group']!=k:
                raise ValueError('FALSY_Y_SECTION_INDEX')
            left,right=regions[k]
            mid=(left+right)/2
            group_members={i for i,j in ys[k]['members']}
            signs=[]
            for i,z in enumerate(eqs):
                if i in group_members:signs.append(0)
                else:
                    if nroots[i]>0 and e.y_interval_count(z,x,left,right):raise ValueError('NONMEMBER_HAS_ROOT_INSIDE_SECTION_BRACKET')
                    signs.append(x.value(z,mid))
        truth=e.formula_value(src['formula'],signs,src['atoms'])
        inside=bool(inside_x and e.domain_on_signs(x,dy,eqs,signs))
        if type(cell['formula_truth']) is not bool or type(cell['in_domain']) is not bool:
            raise ValueError('BOOLEAN_RECEIPT_TYPE_FORGED')
        if not eq(cell['equation_signs'],signs) or cell['formula_truth']!=truth or cell['in_domain']!=inside:
            raise ValueError('FALSE_CELL_PREDICATE_OR_DOMAIN')
    return len(cells)


def check_core(rec):
    e.strict(rec,('schema','source','source_sha256','method','proof','result','scope_guards'))
    if rec['schema']!=e.RECEIPT_SCHEMA or rec['method']!=e.METHOD:raise ValueError('BAD_M18_RECEIPT_SCHEMA')
    if not eq(rec['scope_guards'],e.GUARDS):raise ValueError('FORGED_SCOPE_GUARDS')
    src=rec['source']
    atoms,extras,dx,dy=e.read_source(src)
    if rec['source_sha256']!=hashlib.sha256(canonical(src)).hexdigest():raise ValueError('SOURCE_HASH_MISMATCH')
    proof=rec['proof']
    e.strict(proof,('projection_factors','critical_squarefree','root_bound','x_root_intervals','x_cells'))
    critical=projection_check(extras,proof['projection_factors'],proof['critical_squarefree'])
    B=m.bound(critical)
    if proof['root_bound']!=str(B):raise ValueError('CRITICAL_BOUND_TAMPER')
    intervals=[]
    for qrow in proof['x_root_intervals']:
        e.strict(qrow,('left','right','count'))
        l,r=q(qrow['left']),q(qrow['right'])
        if type(qrow['count']) is not int or qrow['count']!=1:raise ValueError('ROOT_COUNT_FORGED')
        if not -B<l<r<B or r-l>Q(1,256):raise ValueError('INVALID_X_ROOT_INTERVAL')
        if intervals and l<=intervals[-1][1]:raise ValueError('OVERLAPPING_X_ROOT_INTERVAL')
        if a.root_count(critical,l,r)!=1:raise ValueError('X_ROOT_NOT_UNIQUE')
        intervals.append((l,r))
    if len(intervals)>16:raise ValueError('TOO_MANY_BASE_SECTIONS')
    if a.root_count(critical,-B,B)!=len(intervals):raise ValueError('OMITTED_X_PROJECTION_ROOT')
    rows=proof['x_cells']
    if type(rows) is not list or len(rows)!=2*len(intervals)+1:raise ValueError('INCOMPLETE_X_CELLS')
    total=0;decisive=None
    for i,row in enumerate(rows):
        if i%2==0:
            j=i//2
            if j==0:xval=-B-1
            elif j==len(intervals):xval=B+1
            else:xval=(intervals[j-1][1]+intervals[j][0])/2
            x=e.XPoint(critical,None,xval)
            if row.get('kind')!='open_x' or row.get('x_root_index') is not None or row.get('x_sample')!=str(xval):
                raise ValueError('WRONG_RATIONAL_X_SAMPLE')
        else:
            j=i//2;x=e.XPoint(critical,intervals[j],None)
            if row.get('kind')!='algebraic_x_section' or type(row.get('x_root_index')) is not int or row['x_root_index']!=j or row.get('x_sample') is not None:
                raise ValueError('WRONG_ALGEBRAIC_X_SECTION')
        total+=check_y_lift(row,x,extras,dx,dy,src)
        if total>850:raise ValueError('EXCESSIVE_TOTAL_CELLS')
        for jj,cell in enumerate(row['cells']):
            if cell['in_domain'] and (cell['formula_truth'] if src['quantifier']=='EXISTS' else not cell['formula_truth']):
                if decisive is None:decisive=[i,jj]
    target=rec['result']
    e.strict(target,('quantifier','truth','decisive_cell'))
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    if target['quantifier']!=src['quantifier'] or type(target['truth']) is not bool or target['truth']!=truth or not eq(target['decisive_cell'],decisive):
        raise ValueError('FALSIFIED_GLOBAL_QUANTIFIER')
    return len(intervals),total,truth


def verify(receipt):
    try:
        roots,cells,truth=check_core(receipt)
        return Verdict(True,f'PASS | critical_x={roots} bivariate_cells={cells} truth={truth}')
    except (a.Incomplete,ValueError,TypeError,KeyError,ArithmeticError,ZeroDivisionError,OverflowError,RecursionError,IndexError,AttributeError,AssertionError) as er:
        return Verdict(False,'REJECT | '+str(er))
