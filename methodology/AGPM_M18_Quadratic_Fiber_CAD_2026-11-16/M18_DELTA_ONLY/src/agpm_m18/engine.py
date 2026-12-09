"""Exact restricted 2D sign-CAD with degree_y <= 2 over rational-polynomial x.

Proof domain is a well-oriented input family: for every pair of generically
positive-degree fiber polynomials, their y-resultant is nonzero as Q[x],
and every quadratic fiber discriminant is not identically zero.  Then
projection coefficients, discriminants and resultants delineate all y roots
on open x sectors. On each algebraic x section the full fiber is recomputed.
No arbitrary 2D CAD claim or float proof.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import cmp_to_key
from fractions import Fraction as Q
from itertools import combinations
from . import _m16_checker_ref as m
from . import algebra as a

SOURCE_SCHEMA='agpm-m18-quadratic-fiber-source-v1'
RECEIPT_SCHEMA='agpm-m18-quadratic-fiber-sign-cad-receipt-v1'
METHOD='STURM_PROJECTION_RESULTANT_DISCRIMINANT_QUADRATIC_VERTICAL_LIFT_V1'
GUARDS={
    'rh_proved':False,'grh_proved':False,'bsd_proved':False,
    'lean_coq_checked':False,'general_cad':False,'complete_multivariate_qe':False,
    'arbitrary_y_degree':False,'all_degenerate_inputs_solved':False,
    'unbounded_height_claim':False,'falsification_samples_are_proof':False
}
REL={'<','<=','>','>=','=','!='}


def strict(x,keys):
    if type(x) is not dict or set(x)!=set(keys):raise ValueError('M18_BAD_FIELDS')


def read_source(src):
    strict(src,('schema','source_id','variables','domain','atoms','formula','quantifier'))
    if src['schema']!=SOURCE_SCHEMA or src['variables']!=['x','y'] or src['quantifier'] not in ('EXISTS','FORALL'):
        raise ValueError('M18_BAD_SOURCE_DOMAIN')
    sid=src['source_id']
    if type(sid) is not str or not sid.isascii() or not 1<=len(sid)<=64 or not sid.replace('_','').isalnum():
        raise ValueError('M18_INVALID_SOURCE_ID')
    strict(src['domain'],('x','y'))
    dx,dy=a.parse_domain(src['domain']['x']),a.parse_domain(src['domain']['y'])
    atom=src['atoms']
    if type(atom) is not list or not 1<=len(atom)<=5:raise ValueError('M18_ATOM_COUNT')
    polys=[]
    for t in atom:
        strict(t,('b','a','c','relation'))
        if type(t['relation']) is not str or t['relation'] not in REL:raise ValueError('M18_RELATION')
        polys.append((a.polynomial(t['b']),a.polynomial(t['a']),a.polynomial(t['c'])))
    n=[0]
    def walk(f,depth=0):
        n[0]+=1
        if n[0]>96 or depth>12 or type(f) is not dict or len(f)!=1:raise ValueError('M18_FORMULA_DEPTH')
        k,v=next(iter(f.items()))
        if k=='atom':
            if type(v) is not int or not 0<=v<len(atom):raise ValueError('M18_ATOM_INDEX')
        elif k in ('all','any'):
            if type(v) is not list or not 1<=len(v)<=8:raise ValueError('M18_FORMULA_ARITY')
            for q in v:walk(q,depth+1)
        elif k=='not':walk(v,depth+1)
        else:raise ValueError('M18_UNKNOWN_FORMULA_OPERATOR')
    walk(src['formula'])
    extras=list(polys)
    # Exact y-domain endpoint sections are included as root equations.
    if dy[0] is not None:extras.append(({0:-dy[0]},{0:Q(1)},{}))
    if dy[1] is not None:extras.append(({0:dy[1]},{0:Q(-1)},{}))
    # x-only endpoint equations are projection coefficients, not fiber roots.
    if dx[0] is not None:extras.append(({0:-dx[0],1:Q(1)},{},{}))
    if dx[1] is not None:extras.append(({0:dx[1],1:Q(-1)},{},{}))
    return polys,extras,dx,dy


def generic_degree(eq):
    return next((j for j in (2,1,0) if eq[j]),-1)


def scalar_multiple(p,q):
    """Detect safe constant-rational scalar multiples (not Q(x) multiples)."""
    ratio=None
    for i in range(3):
        ex=sorted(set(p[i])|set(q[i]))
        for k in ex:
            x=p[i].get(k,Q(0));y=q[i].get(k,Q(0))
            if not x and not y:continue
            if not x or not y:return False
            t=x/y
            if ratio is None:ratio=t
            elif t!=ratio:return False
    return ratio is not None


def projection(extras):
    candidates=[];checked=0
    for p in extras:
        candidates.extend(v for v in p if m.degree(v)>0)
        if generic_degree(p)==2:
            # bivariate discriminant a^2 - 4bc
            disc=m.sub(m.mult(p[1],p[1]),m.scale(m.mult(p[2],p[0]),Q(4)))
            if not disc:raise a.Incomplete('IDENTICALLY_ZERO_GENERIC_DISCRIMINANT')
            candidates.append(disc)
    for p,q in combinations(extras,2):
        if generic_degree(p)<1 or generic_degree(q)<1:continue
        checked+=1
        if scalar_multiple(p,q):continue
        res=a.resultant(p,q)
        if not res:raise a.Incomplete('IDENTICALLY_ZERO_GENERIC_RESULTANT')
        candidates.append(res)
    allp={tuple(m.dense(m.monic(v))) for v in candidates if m.degree(v)>0}
    factors=sorted((m.from_dense_unbounded(z) for z in allp),key=lambda v:(m.degree(v),tuple(m.dense(v))))
    if len(factors)>80:raise a.Incomplete('TOO_MANY_PROJECTION_POLYNOMIALS')
    total=sum(m.degree(p) for p in factors)
    if total>42:raise a.Incomplete('PROJECTION_DEGREE_BUDGET')
    product={0:Q(1)}
    for p in factors:product=m.mult(product,p)
    whole=m.sf(product)
    if m.degree(whole)>30:raise a.Incomplete('SQUAREFREE_DEGREE_BUDGET')
    return factors,whole


@dataclass(frozen=True)
class XPoint:
    p:dict
    bracket:tuple|None
    rational:Q|None
    def sign(self,poly):
        return m.signed(m.poly_at(poly,self.rational)) if self.rational is not None else a.sign_at_root(self.p,self.bracket,poly)
    def value(self,eq,y):
        return self.sign(a.poly_in_y_at_rational(eq,y))


def deg_y(eq,x):return a.y_degree(eq,x.sign)


def y_count_less(eq,x,t):
    """Number of DISTINCT real fiber roots strictly below rational t.

    The calling context requires f(alpha,t) != 0; a degenerate
    y-polynomial identically zero has no boundary roots.
    """
    d=deg_y(eq,x)
    if d<=0:return 0
    b,aa,c=eq
    v=x.value(eq,t)
    if v==0:raise a.Incomplete('ROOT_AT_RATIONAL_Y_SAMPLE')
    if d==1:return 1 if v*x.sign(aa)>0 else 0
    disc=m.sub(m.mult(aa,aa),m.scale(m.mult(c,b),Q(4)))
    sd=x.sign(disc);sc=x.sign(c)
    if sd<0:return 0
    der=x.sign(m.add(aa,m.scale(c,2*t)))
    if sd==0:return 1 if der*sc>0 else 0
    if v*sc<0:return 1
    return 0 if der*sc<0 else 2


def y_total(eq,x):
    d=deg_y(eq,x)
    if d<=0:return 0
    if d==1:return 1
    b,aa,c=eq
    disc=m.sub(m.mult(aa,aa),m.scale(m.mult(c,b),Q(4)))
    sd=x.sign(disc)
    return 2 if sd>0 else 1 if sd==0 else 0


def y_interval_count(eq,x,l,r):
    if x.value(eq,l)==0 or x.value(eq,r)==0:raise a.Incomplete('Y_ROOT_AT_BRACKET_ENDPOINT')
    return y_count_less(eq,x,r)-y_count_less(eq,x,l)


def cut_y(eq,x,l,r):
    for num,den in ((1,2),(1,3),(2,3),(1,5),(2,5),(3,7),(4,7),(3,11)):
        t=l+(r-l)*Q(num,den)
        if x.value(eq,t)!=0:return t
    raise a.Incomplete('Y_RATIONAL_SPLIT_EXHAUSTED')


def isolate_y(eq,x,width=Q(1,128)):
    n=y_total(eq,x)
    if n==0:return []
    B=Q(1)
    for _ in range(25):
        if x.value(eq,-B)!=0 and x.value(eq,B)!=0:
            if y_count_less(eq,x,-B)==0 and y_count_less(eq,x,B)==n:break
        B*=2
    else:raise a.Incomplete('Y_BOUND_SEARCH_BUDGET')
    stack=[(-B,B,n,0)];res=[]
    while stack:
        l,r,count,depth=stack.pop()
        if not count:continue
        if depth>90:raise a.Incomplete('Y_ISOLATION_BUDGET')
        if count==1 and r-l<=width:res.append((l,r));continue
        cut=cut_y(eq,x,l,r)
        k=y_interval_count(eq,x,l,cut)
        stack.extend([(cut,r,count-k,depth+1),(l,cut,k,depth+1)])
    return sorted(res)


def refine_y(eq,x,bracket):
    l,r=bracket
    if y_interval_count(eq,x,l,r)!=1:raise a.Incomplete('Y_BRACKET_NOT_ONE_ROOT')
    t=cut_y(eq,x,l,r)
    return (l,t) if y_interval_count(eq,x,l,t)==1 else (t,r)


def shared_linear(e1,e2,x):
    """Returns linear poly (v,u) in y if exactly one shared real root,
    'PROPORTIONAL' if all distinct roots shared, or None.
    Checks equality algebraically at x using quadratic remainder.
    """
    p,q=e1,e2
    dp,dq=deg_y(p,x),deg_y(q,x)
    if dp<1 or dq<1:return None
    if dp==1 and dq==1:
        if x.sign(m.sub(m.mult(p[1],q[0]),m.mult(q[1],p[0])))==0:return 'PROPORTIONAL'
        return None
    if dp==1 or dq==1:
        v,u=(p[0],p[1]) if dp==1 else (q[0],q[1])
        other=q if dp==1 else p
    else:
        other=p
        u=m.sub(m.mult(q[2],p[1]),m.mult(p[2],q[1]))
        v=m.sub(m.mult(q[2],p[0]),m.mult(p[2],q[0]))
        if x.sign(u)==0:
            return 'PROPORTIONAL' if x.sign(v)==0 else None
    if x.sign(u)==0:return None
    check=m.add(m.sub(m.mult(other[0],m.mult(u,u)),m.mult(other[1],m.mult(v,u))),m.mult(other[2],m.mult(v,v)))
    if x.sign(check)!=0:return None
    return v,u


def bracket_contains_linear_root(x,L,bracket):
    v,u=L;l,r=bracket
    a0=x.sign(m.add(v,m.scale(u,l)))
    a1=x.sign(m.add(v,m.scale(u,r)))
    if a0==0 or a1==0:raise a.Incomplete('LINEAR_COMMON_ROOT_ON_ISOLATOR_BOUNDARY')
    return a0*a1<0


def group_roots(eqs,x,brackets):
    labels=[(i,j) for i,rr in enumerate(brackets) for j in range(len(rr))]
    parent={v:v for v in labels}
    def find(z):
        while parent[z]!=z:
            z=parent[z]
        return z
    def join(v,w):
        a0=find(v);b0=find(w)
        if a0!=b0:parent[b0]=a0
    for i,j in combinations(range(len(eqs)),2):
        if not brackets[i] or not brackets[j]:continue
        L=shared_linear(eqs[i],eqs[j],x)
        if L is None:continue
        if L=='PROPORTIONAL':
            if len(brackets[i])!=len(brackets[j]):raise a.Incomplete('INCONSISTENT_PROPORTIONAL_ROOTS')
            for k in range(len(brackets[i])):join((i,k),(j,k))
        else:
            matches_i=[k for k,b in enumerate(brackets[i]) if bracket_contains_linear_root(x,L,b)]
            matches_j=[k for k,b in enumerate(brackets[j]) if bracket_contains_linear_root(x,L,b)]
            if len(matches_i)!=1 or len(matches_j)!=1:raise a.Incomplete('SHARED_ROOT_NOT_ISOLATED')
            join((i,matches_i[0]),(j,matches_j[0]))
    group_map={}
    for v in labels:group_map.setdefault(find(v),[]).append(v)
    groups=list(group_map.values())
    for g in groups:g.sort()
    # Refine every individual isolator until distinct root groups separate.
    for step in range(105):
        region=[(max(brackets[i][j][0] for i,j in g),min(brackets[i][j][1] for i,j in g),g) for g in groups]
        if any(l>=r for l,r,_ in region):raise a.Incomplete('COINCIDENT_ROOT_BRACKET_MISMATCH')
        region.sort(key=lambda z:(z[0],z[1]))
        if all(region[k][1]<region[k+1][0] for k in range(len(region)-1)):
            return [{'members':[[i,j] for i,j in g], 'left':str(l),'right':str(r)} for l,r,g in region]
        for i,rr in enumerate(brackets):
            for j,b in enumerate(rr):brackets[i][j]=refine_y(eqs[i],x,b)
    raise a.Incomplete('UNSEPARATED_DISTINCT_Y_ROOTS')


def domain_on_signs(x,dy,eqs,sg,group_members=None):
    """Domain y uses extra y-boundary eqs; sign from precise cell sample/section."""
    lo,hi,lc,hc=dy
    # Conditions are y-lo >=0 and hi-y >=0, respectively.
    if lo is not None:
        i=next(i for i,p in enumerate(eqs) if p==({0:-lo},{0:Q(1)},{}))
        val=sg[i]
        if val<0 or val==0 and not lc:return False
    if hi is not None:
        i=next(i for i,p in enumerate(eqs) if p==({0:hi},{0:Q(-1)},{}))
        val=sg[i]
        if val<0 or val==0 and not hc:return False
    return True


def x_in_domain(x,dx):
    lo,hi,lc,hc=dx
    if lo is not None:
        z=x.sign({0:-lo,1:Q(1)})
        if z<0 or z==0 and not lc:return False
    if hi is not None:
        z=x.sign({0:hi,1:Q(-1)})
        if z<0 or z==0 and not hc:return False
    return True


def formula_value(node,sg,atoms):
    k,v=next(iter(node.items()))
    if k=='atom':
        s=sg[v];rel=atoms[v]['relation']
        return {'<':s<0,'<=':s<=0,'>':s>0,'>=':s>=0,'=':s==0,'!=':s!=0}[rel]
    if k=='all':return all(formula_value(q,sg,atoms) for q in v)
    if k=='any':return any(formula_value(q,sg,atoms) for q in v)
    return not formula_value(v,sg,atoms)


def lift(x,eqs,dx,dy,src,kind,root_idx=None):
    bracket_list=[isolate_y(p,x) for p in eqs]
    groups=group_roots(eqs,x,bracket_list)
    if len(groups)>16:raise a.Incomplete('TOO_MANY_Y_SECTIONS')
    cells=[]
    for j in range(len(groups)+1):
        if not groups:y=Q(0)
        elif j==0:y=Q(groups[0]['left'])-1
        elif j==len(groups):y=Q(groups[-1]['right'])+1
        else:y=(Q(groups[j-1]['right'])+Q(groups[j]['left']))/2
        signs=[x.value(p,y) for p in eqs]
        if any(s==0 for s in signs if s is not None):
            # This is allowed only when the entire specialization vanishes.
            for i,s in enumerate(signs):
                if s==0 and deg_y(eqs[i],x)>=1:raise a.Incomplete('OPEN_Y_SAMPLE_ON_ROOT')
        cells.append({'kind':'open_y','y_sample':str(y),'equation_signs':signs,
            'in_domain':bool(x_in_domain(x,dx) and domain_on_signs(x,dy,eqs,signs)),
            'formula_truth':bool(formula_value(src['formula'],signs,src['atoms']))})
        if j<len(groups):
            g=groups[j];l=Q(g['left']);r=Q(g['right']);y=(l+r)/2
            members={i for i,_ in g['members']}
            ss=[0 if i in members else x.value(p,y) for i,p in enumerate(eqs)]
            if any(ss[i]==0 for i in range(len(eqs)) if i not in members and deg_y(eqs[i],x)>=1):
                raise a.Incomplete('Y_SECTION_NONMEMBER_SPURIOUS_ZERO')
            cells.append({'kind':'section_y','root_group':j,'equation_signs':ss,
                'in_domain':bool(x_in_domain(x,dx) and domain_on_signs(x,dy,eqs,ss)),
                'formula_truth':bool(formula_value(src['formula'],ss,src['atoms']))})
    return {'kind':kind,'x_root_index':root_idx,'x_sample':str(x.rational) if x.rational is not None else None,
            'y_roots':groups,'cells':cells}


def build(src,root_width=Q(1,256)):
    atoms,eqs,dx,dy=read_source(src)
    factors,critical=projection(eqs)
    roots,B=a.isolate(critical,width=root_width)
    if len(roots)>16:raise a.Incomplete('ROOT_COUNT_BUDGET')
    xrows=[];total=0
    for j in range(len(roots)+1):
        if j==0:x=-B-1
        elif j==len(roots):x=B+1
        else:x=(roots[j-1][1]+roots[j][0])/2
        row=lift(XPoint(critical,None,x),eqs,dx,dy,src,'open_x')
        xrows.append(row);total+=len(row['cells'])
        if j<len(roots):
            row=lift(XPoint(critical,roots[j],None),eqs,dx,dy,src,'algebraic_x_section',j)
            xrows.append(row);total+=len(row['cells'])
        if total>850:raise a.Incomplete('M18_TWO_DIMENSION_CELL_BUDGET')
    decisive=None
    for i,row in enumerate(xrows):
        for j,cell in enumerate(row['cells']):
            if cell['in_domain'] and (cell['formula_truth'] if src['quantifier']=='EXISTS' else not cell['formula_truth']):
                decisive=[i,j];break
        if decisive is not None:break
    truth=decisive is not None if src['quantifier']=='EXISTS' else decisive is None
    return {'projection_factors':[m.dense(f) for f in factors],
            'critical_squarefree':m.dense(critical),'root_bound':str(B),
            'x_root_intervals':[{'left':str(l),'right':str(r),'count':1} for l,r in roots],
            'x_cells':xrows}, {'quantifier':src['quantifier'],'truth':bool(truth),'decisive_cell':decisive}
