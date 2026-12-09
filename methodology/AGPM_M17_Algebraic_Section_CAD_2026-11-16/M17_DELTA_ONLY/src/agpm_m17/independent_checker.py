"""Independent M17 checker. NEVER imports M17 producer or M16 producer.

Reads pinned unchanged M16 checker (sparse arithmetic) as its base verifier;
validates algebraic root isolation, exact signs, and every vertical cell anew.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cmp_to_key
import hashlib,json
from . import _m16_checker_ref as m

SCHEMA='agpm-m17-algebraic-base-vertical-cad-receipt-v1'
METHOD='STURM_ALGEBRAIC_X_SECTIONS_VERTICAL_AFFINE_SIGN_CAD'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'general_cad':False,'general_quantifier_elimination':False,
        'arbitrary_y_degree':False,'unverified_algebraic_floats':False,
        'external_theorem_auto_trusted':False}

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def count(p,l,r):
    if m.poly_at(p,l)==0 or m.poly_at(p,r)==0:raise ValueError('ROOT_BOUNDARY_UNSAFE')
    arr=m.chain(p)
    return m.sturm_at(arr,l)-m.sturm_at(arr,r)


def refine(p,l,r):
    for num,den in ((2,3),(1,2),(1,3),(3,5),(2,5),(1,7)):
        t=l+(r-l)*Q(num,den)
        if m.poly_at(p,t)==0:continue
        before=count(p,l,t)
        if before==1:return l,t
        if before==0:return t,r
        raise ValueError('INVALID_REFINEMENT_ROOT_COUNT')
    raise ValueError('REFINEMENT_CUT_EXHAUSTED')


def root_sign(p,f,bracket):
    if not f:return 0
    if m.degree(f)==0:return m.signed(f[0])
    l,r=bracket
    shared=m.euclid(p,f)
    if m.degree(shared)>0 and count(shared,l,r)==1:return 0
    for _ in range(110):
        if m.poly_at(f,l)!=0 and m.poly_at(f,r)!=0 and count(f,l,r)==0:
            return m.signed(m.poly_at(f,r))
        l,r=refine(p,l,r)
    raise ValueError('ALGEBRAIC_SIGN_REFINE_EXHAUSTED')


def verify_sections(p,bracket,root_index,source,eq,extras,dx,dy,receipt_row):
    m.strict(receipt_row,('kind','root_index','y_roots','cells'))
    if receipt_row['kind']!='algebraic_x_section' or type(receipt_row['root_index']) is not int or receipt_row['root_index']!=root_index:
        raise ValueError('WRONG_ALGEBRAIC_X_INDEX')
    def sg(f):return root_sign(p,f,bracket)
    active=[j for j,(a,b) in enumerate(extras) if sg(a)!=0]
    def comp(i,j):
        a,b=extras[i];c,d=extras[j]
        return sg(m.sub(m.mult(a,d),m.mult(c,b)))*sg(a)*sg(c)
    order=sorted(active,key=cmp_to_key(comp))
    groups=[]
    for i in order:
        if groups and comp(groups[-1][0],i)==0:groups[-1].append(i)
        else:groups.append([i])
    for g in groups:g.sort()
    expected_groups=[{'vanishing_equation_ids':g} for g in groups]
    if not m.typed_equal(receipt_row['y_roots'],expected_groups):raise ValueError('ALTERED_ALGEBRAIC_Y_ROOT_ORDER')
    def within_x():
        lo=dx[0] is None or (sg({0:-dx[0],1:Q(1)})>=0 if dx[2] else sg({0:-dx[0],1:Q(1)})>0)
        hi=dx[1] is None or (sg({0:dx[1],1:Q(-1)})>=0 if dx[3] else sg({0:dx[1],1:Q(-1)})>0)
        return lo and hi
    inside_x=within_x()
    def root_compare_y(j,y):
        a,b=extras[j]
        return sg(m.add(m.scale(a,y),b))*sg(a)
    def on_line(test_eq,rep):
        a,b=test_eq;c,d=extras[rep]
        return sg(m.sub(m.mult(c,b),m.mult(a,d)))*sg(c)
    def section_y_domain(rep):
        lo=dy[0] is None or (on_line(({0:Q(1)},{0:-dy[0]}),rep)>=0 if dy[2] else on_line(({0:Q(1)},{0:-dy[0]}),rep)>0)
        hi=dy[1] is None or (on_line(({0:Q(-1)},{0:dy[1]}),rep)>=0 if dy[3] else on_line(({0:Q(-1)},{0:dy[1]}),rep)>0)
        return lo and hi
    cells=receipt_row['cells']
    if type(cells) is not list or len(cells)!=2*len(groups)+1:raise ValueError('INCOMPLETE_Y_CELL_PARTITION')
    for idx,row in enumerate(cells):
        if idx%2==0:
            m.strict(row,('kind','y_sample','atom_signs','in_domain','formula_truth'))
            y=m.rat(row['y_sample'],False)
            if max(y.numerator.bit_length(),y.denominator.bit_length())>3072:raise ValueError('Y_SAMPLE_RESOURCE_CAP')
            k=idx//2
            for j,g in enumerate(groups):
                cmp_y=root_compare_y(g[0],y)
                if (j<k and cmp_y<=0) or (j>=k and cmp_y>=0):raise ValueError('Y_SAMPLE_NOT_IN_CERTIFIED_VERTICAL_GAP')
            atom_signs=[sg(m.add(m.scale(a,y),b)) for a,b in eq]
            domain_y=m.contains(y,dy)
            expected={'kind':'open_y','y_sample':row['y_sample'],'atom_signs':atom_signs,
                 'in_domain':bool(inside_x and domain_y),
                 'formula_truth':bool(m.semantic(source['formula'],atom_signs,source['atoms']))}
        else:
            m.strict(row,('kind','vanishing_equation_ids','atom_signs','in_domain','formula_truth'))
            k=idx//2;g=groups[k];rep=g[0]
            atom_signs=[on_line(v,rep) for v in eq]
            expected={'kind':'section_y','vanishing_equation_ids':g,'atom_signs':atom_signs,
                'in_domain':bool(inside_x and section_y_domain(rep)),
                'formula_truth':bool(m.semantic(source['formula'],atom_signs,source['atoms']))}
        if not m.typed_equal(row,expected):raise ValueError(f'FALSE_ALGEBRAIC_Y_CELL_{root_index}_{idx}')
    return len(cells)


def check_core(receipt):
    m.strict(receipt,('schema','source','source_sha256','method','proof','result','scope_guards'))
    if receipt['schema']!=SCHEMA or receipt['method']!=METHOD:raise ValueError('BAD_M17_RECEIPT_SCHEMA')
    if not m.typed_equal(receipt['scope_guards'],GUARDS):raise ValueError('SCOPE_PROMOTION')
    source=receipt['source']
    atoms,extras,dx,dy=m.source_parts(source)
    canonical=(json.dumps(source,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
    if receipt['source_sha256']!=hashlib.sha256(canonical).hexdigest():raise ValueError('SOURCE_HASH')
    factors=m.projection(extras)
    p=m.global_poly(factors)
    proof=receipt['proof']
    m.strict(proof,('projection_factors','global_squarefree','root_bound','x_root_intervals','x_cells'))
    if not m.typed_equal(proof['projection_factors'],[m.dense(v) for v in factors]):raise ValueError('FALSY_PROJECTION')
    if not m.typed_equal(proof['global_squarefree'],m.dense(p)):raise ValueError('FALSY_SQUAREFREE')
    B=m.bound(p)
    if proof['root_bound']!=str(B):raise ValueError('FALSY_ROOT_BOUND')
    brackets=[]
    for row in proof['x_root_intervals']:
        m.strict(row,('left','right','root_count'))
        l=m.rat(row['left'],False);r=m.rat(row['right'],False)
        if type(row['root_count']) is not int or row['root_count']!=1:raise ValueError('FALSY_ROOT_COUNT')
        if not -B<l<r<B or r-l>Q(1,128):raise ValueError('INVALID_ROOT_INTERVAL')
        if brackets and l<brackets[-1][1]:raise ValueError('OVERLAPPING_ROOT_INTERVALS')
        if count(p,l,r)!=1:raise ValueError('NOT_ONE_ROOT')
        brackets.append((l,r))
    if len(brackets)>18:raise ValueError('TOO_MANY_ROOTS')
    if count(p,-B,B)!=len(brackets):raise ValueError('MISSING_PROJECTION_ROOTS')
    cells=proof['x_cells']
    if type(cells) is not list or len(cells)!=2*len(brackets)+1:raise ValueError('INCOMPLETE_X_PARTITION')
    totalcells=0;decisive=None
    for i,row in enumerate(cells):
        if i%2==0:
            k=i//2
            if k==0:x=-B-Q(1)
            elif k==len(brackets):x=B+Q(1)
            else:x=(brackets[k-1][1]+brackets[k][0])/2
            expected=m.expected_x(x,'open_x',source,atoms,extras,dx,dy)
            if not m.typed_equal(row,expected):raise ValueError(f'FALSE_RATIONAL_X_CELL_{i}')
            amount=len(expected['cells'])
        else:
            k=i//2
            amount=verify_sections(p,brackets[k],k,source,atoms,extras,dx,dy,row)
        totalcells+=amount
        if totalcells>1050:raise ValueError('TWO_DIMENSION_CELL_LIMIT')
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if source['quantifier']=='EXISTS' else not c['formula_truth']):
                if decisive is None:decisive=[i,j]
    result=receipt['result'];m.strict(result,('quantifier','truth','decisive_cell'))
    truth=(decisive is not None) if source['quantifier']=='EXISTS' else (decisive is None)
    if result['quantifier']!=source['quantifier'] or type(result['truth']) is not bool or result['truth']!=truth or not m.typed_equal(result['decisive_cell'],decisive):
        raise ValueError('FALSE_FINAL_QUANTIFIER_VERDICT')
    return len(brackets),totalcells,truth


def verify(receipt):
    try:
        roots,cells,truth=check_core(receipt)
        return Verification(True,'ACCEPTED',f'roots={roots} cells={cells} truth={truth}')
    except (ValueError,TypeError,KeyError,ArithmeticError,ZeroDivisionError,OverflowError,IndexError,AssertionError,RecursionError,AttributeError) as err:
        return Verification(False,'REJECTED',str(err))
