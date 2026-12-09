"""Untrusted producer for exact algebraic-x sections in vertical-affine CAD.

Uses pinned *M16 producer* arithmetic, not the M16 independent checker.
See checker.py for a disjoint sparse-polynomial recomputation.
"""
from __future__ import annotations
import hashlib
from functools import cmp_to_key
from fractions import Fraction as Q
from . import _m16_producer_ref as m

SOURCE_SCHEMA=m.SCHEMA
RECEIPT_SCHEMA='agpm-m17-algebraic-base-vertical-cad-receipt-v1'
METHOD='STURM_ALGEBRAIC_X_SECTIONS_VERTICAL_AFFINE_SIGN_CAD'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'general_cad':False,'general_quantifier_elimination':False,
        'arbitrary_y_degree':False,'unverified_algebraic_floats':False,
        'external_theorem_auto_trusted':False}

class Unknown(Exception):pass


def count(p,l,r):
    if m.polyval(p,l)==0 or m.polyval(p,r)==0:raise ValueError('ROOT_BOUNDARY')
    ch=m.sturm(p)
    return m.variation(ch,l)-m.variation(ch,r)


def cut_no_root(p,l,r):
    for d in (2,3,5,7,11,13,17):
        t=l+(r-l)/d
        if m.polyval(p,t)!=0:return t
    raise Unknown('RATIONAL_SPLIT_EXHAUSTED')


def shrink(p,l,r):
    t=cut_no_root(p,l,r)
    k=count(p,l,t)
    if k==1:return l,t
    if k==0:return t,r
    raise Unknown('INVALID_SINGLE_ROOT_BRACKET')


def root_intervals(p,maxroots=18):
    if len(p)<2:return []
    B=m.root_bound(p)
    total=count(p,-B,B)
    if total>maxroots:raise Unknown('TOO_MANY_ALGEBRAIC_ROOTS')
    stack=[(-B,B,total,0)]; ans=[]
    while stack:
        l,r,n,depth=stack.pop()
        if not n:continue
        if depth>90 or len(ans)+len(stack)>450:raise Unknown('STURM_ISOLATION_BUDGET')
        if n==1 and r-l<=Q(1,128):ans.append((l,r));continue
        t=cut_no_root(p,l,r);left=count(p,l,t)
        stack.append((t,r,n-left,depth+1));stack.append((l,t,left,depth+1))
    return sorted(ans)


def root_sign(p,f,interval):
    """Certified sign of f at unique real P-root in an open rational bracket."""
    if f==(Q(0),):return 0
    if len(f)<2:return m.sign(f[0])
    l,r=interval
    g=m.gcdpoly(p,f)
    if len(g)>1 and count(g,l,r)==1:return 0
    for k in range(104):
        if m.polyval(f,l)!=0 and m.polyval(f,r)!=0 and count(f,l,r)==0:
            return m.sign(m.polyval(f,l))
        l,r=shrink(p,l,r)
    raise Unknown('ALGEBRAIC_SIGN_PRECISION_BUDGET')


def near_root(p,interval,idx):
    l,r=interval
    for _ in range(idx):l,r=shrink(p,l,r)
    return (l+r)/2


def algebraic_x_section(p,interval,section_index,parsed,eqs,dx,dy,src):
    def sg(f):return root_sign(p,f,interval)
    active=[i for i,(a,b) in enumerate(eqs) if sg(a)!=0]
    def cmp_root(i,j):
        a,b=eqs[i];c,d=eqs[j]
        return sg(m.minus(m.mul(a,d),m.mul(c,b)))*sg(a)*sg(c)
    ordered=sorted(active,key=cmp_to_key(cmp_root));groups=[]
    for j in ordered:
        if groups and cmp_root(groups[-1][0],j)==0:groups[-1].append(j)
        else:groups.append([j])
    for group in groups:group.sort()
    def domain_x():
        lower=dx[0] is None or (sg(( -dx[0],Q(1)))>=0 if dx[2] else sg((-dx[0],Q(1)))>0)
        upper=dx[1] is None or (sg((dx[1],Q(-1)))>=0 if dx[3] else sg((dx[1],Q(-1)))>0)
        return lower and upper
    onx=domain_x()
    def yrelation(eq,y):
        a,b=eq
        return sg(m.plus(tuple(v*y for v in a),b))*sg(a) if sg(a)!=0 else 0
    def y_position(y):
        # -b/a < y  iff  sign(a*y+b)*sign(a) > 0
        return [yrelation(eqs[g[0]],y) for g in groups]
    ys=None
    for depth in range(116):
        t=near_root(p,interval,depth)
        try:
            values=[-m.polyval(eqs[g[0]][1],t)/m.polyval(eqs[g[0]][0],t) for g in groups]
        except ZeroDivisionError:continue
        candidates=([values[0]-1]+[(values[j-1]+values[j])/2 for j in range(1,len(values))]+[values[-1]+1]) if values else [Q(0)]
        valid=True
        for j,y in enumerate(candidates):
            pos=y_position(y)
            if not all(pos[k]>0 for k in range(j)) or not all(pos[k]<0 for k in range(j,len(groups))):
                valid=False;break
        if valid:ys=candidates;break
    if ys is None:raise Unknown('ALGEBRAIC_VERTICAL_SAMPLE_BUDGET')
    # Sign at y = -b_i(alpha)/a_i(alpha) of another line a_j(alpha)y+b_j(alpha).
    def at_section(eq,rep):
        a,b=eq;c,d=eqs[rep]
        return sg(m.minus(m.mul(c,b),m.mul(a,d)))*sg(c)
    def domain_y_open(y):return m.on_domain(y,dy)
    def domain_y_section(rep):
        lo=dy[0] is None or (at_section(((Q(1),),(-dy[0],)),rep)>=0 if dy[2] else at_section(((Q(1),),(-dy[0],)),rep)>0)
        hi=dy[1] is None or (at_section(((Q(-1),),(dy[1],)),rep)>=0 if dy[3] else at_section(((Q(-1),),(dy[1],)),rep)>0)
        return lo and hi
    cells=[]
    for j,y in enumerate(ys):
        ss=[sg(m.plus(tuple(v*y for v in a),b)) for a,b in parsed]
        cells.append({'kind':'open_y','y_sample':str(y),'atom_signs':ss,
                     'in_domain':bool(onx and domain_y_open(y)),
                     'formula_truth':bool(m.bool_formula(src['formula'],ss,src['atoms']))})
        if j<len(groups):
            rep=groups[j][0]
            ss=[at_section((a,b),rep) for a,b in parsed]
            cells.append({'kind':'section_y','vanishing_equation_ids':groups[j],
                         'atom_signs':ss,'in_domain':bool(onx and domain_y_section(rep)),
                         'formula_truth':bool(m.bool_formula(src['formula'],ss,src['atoms']))})
    return {'kind':'algebraic_x_section','root_index':section_index,
            'y_roots':[{'vanishing_equation_ids':g} for g in groups],
            'cells':cells}


def produce(source):
    parsed,dx,dy=m.parse(source)
    eqs=m.all_equations(parsed,dx,dy)
    factors=m.projection_polys(eqs)
    p=m.projection_product(factors)
    intervals=root_intervals(p)
    B=m.root_bound(p)
    xc=[]
    for j in range(len(intervals)+1):
        if j==0:sample=-B-1
        elif j==len(intervals):sample=B+1
        else:sample=(intervals[j-1][1]+intervals[j][0])/2
        xc.append(m.one_x_cell(sample,'open_x',parsed,eqs,dx,dy,source))
        if j<len(intervals):
            xc.append(algebraic_x_section(p,intervals[j],j,parsed,eqs,dx,dy,source))
    if sum(len(c['cells']) for c in xc)>1050:raise Unknown('TWO_DIMENSION_CELL_BUDGET')
    decisive=None
    for i,row in enumerate(xc):
        for j,c in enumerate(row['cells']):
            if c['in_domain'] and (c['formula_truth'] if source['quantifier']=='EXISTS' else not c['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=(decisive is not None) if source['quantifier']=='EXISTS' else decisive is None
    return {'schema':RECEIPT_SCHEMA,'source':source,'source_sha256':hashlib.sha256(m.canon(source)).hexdigest(),
            'method':METHOD,'proof':{'projection_factors':[[str(v) for v in z] for z in factors],
                 'global_squarefree':[str(v) for v in p],'root_bound':str(B),
                 'x_root_intervals':[{'left':str(l),'right':str(r),'root_count':1} for l,r in intervals],
                 'x_cells':xc},
            'result':{'quantifier':source['quantifier'],'truth':truth,'decisive_cell':decisive},
            'scope_guards':dict(GUARDS)}
