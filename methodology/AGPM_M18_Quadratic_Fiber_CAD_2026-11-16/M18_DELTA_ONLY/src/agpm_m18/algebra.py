"""Exact rational polynomial and algebraic-x operations, no floats/SymPy.

The sparse Q[x] operators are byte-identical to M16 independent checker;
all root counts are Sturm, sign-at-algebraic-x is GCD/Sturm isolation.
"""
from __future__ import annotations
from fractions import Fraction as Q
from . import _m16_checker_ref as m

class Incomplete(ValueError):
    """Not proved within this finite, well-oriented CAD scope."""


def canon_q(v):
    return str(v)

def polynomial(obj, degree=3):
    if type(obj) is not list or not 1 <= len(obj) <= degree+1:raise ValueError('POLY_SHAPE')
    q=[m.rat(v) for v in obj]
    if len(q)>1 and q[-1]==0:raise ValueError('NONCANONICAL_POLY_TRAILING_ZERO')
    return m.clean(dict(enumerate(q)))

def parse_domain(d):
    return m.dom(d)

def rational_sign(v):return m.signed(v)

def at(poly,x):return m.poly_at(poly,x)

def poly_add(a,b):return m.add(a,b)

def poly_sub(a,b):return m.sub(a,b)

def poly_mul(a,b):return m.mult(a,b)

def poly_scale(a,v):return m.scale(a,v)

def sqfree(p):return m.sf(p)

def normalize(p):return m.monic(p)

def root_count(p,l,r):
    if m.degree(p)<1:return 0
    if m.poly_at(p,l)==0 or m.poly_at(p,r)==0:raise Incomplete('ROOT_BRACKET_ENDPOINT_ZERO')
    c=m.chain(p)
    return m.sturm_at(c,l)-m.sturm_at(c,r)

def refine(p,l,r):
    if root_count(p,l,r)!=1:raise Incomplete('REFINEMENT_NOT_ONE_ROOT')
    for n,d in ((1,2),(1,3),(2,3),(1,5),(2,5),(3,7),(4,7)):
        cut=l+(r-l)*Q(n,d)
        if m.poly_at(p,cut)==0:continue
        count=root_count(p,l,cut)
        if count==1:return l,cut
        if count==0:return cut,r
    raise Incomplete('REFINEMENT_CUT_EXHAUSTED')

def isolate(p,maxroots=18,width=Q(1,256)):
    if m.degree(p)<1:return [],Q(1)
    B=m.bound(p)
    count=root_count(p,-B,B)
    if count>maxroots:raise Incomplete('TOO_MANY_CRITICAL_ROOTS')
    stack=[(-B,B,count,0)];res=[]
    while stack:
        l,r,n,depth=stack.pop()
        if n==0:continue
        if depth>100 or len(stack)+len(res)>256:raise Incomplete('X_ROOT_ISOLATION_BUDGET')
        if n==1 and r-l<=width:res.append((l,r));continue
        split=None
        for z in (Q(1,2),Q(1,3),Q(2,3),Q(1,5),Q(2,5)):
            k=l+z*(r-l)
            if m.poly_at(p,k)!=0:split=k;break
        if split is None:raise Incomplete('X_CUT_EXHAUSTED')
        left=root_count(p,l,split)
        stack.extend([(split,r,n-left,depth+1),(l,split,left,depth+1)])
    res.sort()
    if len(res)!=count:raise AssertionError('INCOMPLETE_X_ROOTS')
    return res,B

def sign_at_root(p,bracket,f):
    """Exact sign f(alpha), alpha unique P-root in rational interval."""
    if not f:return 0
    if m.degree(f)==0:return m.signed(f[0])
    l,r=bracket
    if root_count(p,l,r)!=1:raise Incomplete('ROOT_REFERENCE_INVALID')
    g=m.euclid(p,f)
    if m.degree(g)>0 and root_count(g,l,r)==1:return 0
    for _ in range(140):
        if m.poly_at(f,l)!=0 and m.poly_at(f,r)!=0 and root_count(f,l,r)==0:
            return m.signed(m.poly_at(f,l))
        l,r=refine(p,l,r)
    raise Incomplete('ALGEBRAIC_X_SIGN_REFINEMENT_BUDGET')

def determinant(matrix):
    """Small Sylvester determinant in exact Q[x], independent of numerical evaluation."""
    from itertools import permutations
    size=len(matrix)
    if size==0:return {0:Q(1)}
    if size>4:raise Incomplete('SYLVESTER_MATRIX_CAP')
    out={}
    for perm in permutations(range(size)):
        inversions=sum(perm[a]>perm[b] for a in range(size) for b in range(a+1,size))
        term={0:Q(-1 if inversions%2 else 1)}
        for row,col in enumerate(perm):term=m.mult(term,matrix[row][col])
        out=m.add(out,term)
    return out

def resultant(p,q):
    """Res_y(P,Q) with their generic y degree, including leading coefficients."""
    dp=max((j for j,c in enumerate(p) if c),default=-1)
    dq=max((j for j,c in enumerate(q) if c),default=-1)
    if dp<=0 or dq<=0:return {}
    def desc(p,d):return [p[j] for j in range(d,-1,-1)]
    a=desc(p,dp);b=desc(q,dq);size=dp+dq;zero={}
    mat=[]
    for offset in range(dq):mat.append([zero]*offset+a+[zero]*(dq-1-offset))
    for offset in range(dp):mat.append([zero]*offset+b+[zero]*(dp-1-offset))
    assert all(len(row)==size for row in mat)
    return determinant(mat)

def poly_rpow(a,n):
    z={0:Q(1)}
    for _ in range(n):z=m.mult(z,a)
    return z

def y_degree(p,sg):
    for d in (2,1,0):
        if sg(p[d])!=0:return d
    return -1

def poly_in_y_at_rational(p,y):
    out={}
    for j,c in enumerate(p):out=m.add(out,m.scale(c,y**j))
    return out
