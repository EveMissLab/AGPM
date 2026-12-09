"""Pure exact rational Q[x], Q[y] and Q[x][y] operations, incl. Sturm.

Q[x] and Q[y] are ascending dense tuples of Fraction, canonical (0,) for 0.
Bivariates are ascending coefficients in y, each coefficient a Q[x] tuple.
Shared low-level arithmetic, not a shared proof producer/verifier.
"""
from __future__ import annotations
from fractions import Fraction as Q
from math import gcd
import json

ZERO = (Q(0),)
ONE = (Q(1),)

def trim(p):
    t = list(p)
    while len(t)>1 and t[-1]==0:t.pop()
    return tuple(t) if t else ZERO

def rat(s):
    if type(s) is not str or not s or len(s)>160 or any(c not in '-/0123456789' for c in s):raise ValueError('noncanonical rational')
    try:q=Q(s)
    except (ValueError,ZeroDivisionError):raise ValueError('bad rational')
    if str(q)!=s or max(q.numerator.bit_length(),q.denominator.bit_length())>512:raise ValueError('bad rational canonical/bit cap')
    return q

def read_poly(a):
    if type(a) is not list or not 1<=len(a)<=12:raise ValueError('polynomial syntax')
    return trim(tuple(rat(s) for s in a))

def enc(p):return [str(v) for v in p]

def add(p,q):return trim(tuple((p[k] if k<len(p) else 0)+(q[k] if k<len(q) else 0) for k in range(max(len(p),len(q)))))

def neg(p):return tuple(-a for a in p)

def sub(p,q):return add(p,neg(q))

def mul(p,q):
    r=[Q(0)]*(len(p)+len(q)-1)
    for i,v in enumerate(p):
        for j,w in enumerate(q):r[i+j]+=v*w
    return trim(r)

def scale(p,c):return trim(tuple(x*c for x in p))

def degree(p):return -1 if p==ZERO else len(p)-1

def at(p,x):
    q=Q(0)
    for c in reversed(p):q=q*x+c
    return q

def derivative(p):return trim(tuple(j*p[j] for j in range(1,len(p))))

def divmodp(p,q):
    if q==ZERO:raise ZeroDivisionError('polynomial divisor 0')
    r=list(p);v=[Q(0)]*max(1,len(p)-len(q)+1)
    while r and len(r)>=len(q) and any(r):
        k=len(r)-len(q);c=r[-1]/q[-1];v[k]=c
        for j in range(len(q)):r[k+j]-=c*q[j]
        while r and r[-1]==0:r.pop()
    return trim(v),trim(r)

def exact_div(p,q):
    out,rem=divmodp(p,q)
    if rem!=ZERO:raise ValueError('inexact polynomial division')
    return out

def monic(p):return ZERO if p==ZERO else scale(p,1/p[-1])

def gcdp(p,q):
    while q!=ZERO:
        _,r=divmodp(p,q);p,q=q,r
    return monic(p)

def squarefree(p):
    if degree(p)<1:return ONE
    return monic(exact_div(p,gcdp(p,derivative(p))))

def sturm(p):
    p=squarefree(p)
    if degree(p)<1:return [p]
    seq=[p,derivative(p)]
    while seq[-1]!=ZERO:
        _,r=divmodp(seq[-2],seq[-1]);r=neg(r)
        if r==ZERO:break
        # divide by positive scalar only, to preserve signs
        seq.append(scale(r, 1/abs(r[-1])))
        if len(seq)>30:raise ValueError('sturm length exceeded')
    return seq

def sg(q):return (q>0)-(q<0)

def variation(seq,x=None,where=None):
    signs=[]
    for poly in seq:
        if where is None:s=sg(at(poly,x))
        elif where=='+inf':s=sg(poly[-1])
        elif where=='-inf':s=sg(poly[-1]) *(-1 if degree(poly)%2 else 1)
        else:raise ValueError('bad inf')
        if s:signs.append(s)
    return sum(a!=b for a,b in zip(signs,signs[1:]))

def count(p,l=None,r=None):
    p=squarefree(p)
    if degree(p)<1:return 0
    if l is not None and at(p,l)==0:raise ValueError('left boundary root')
    if r is not None and at(p,r)==0:raise ValueError('right boundary root')
    s=sturm(p)
    return variation(s,x=l,where='-inf' if l is None else None)-variation(s,x=r,where='+inf' if r is None else None)

def cauchy_bound(p):
    if degree(p)<1:return Q(1)
    n=max(abs(x/p[-1]) for x in p[:-1]);return Q(2)+(n.numerator//n.denominator)

def nonroot_cut(p,l,r):
    for d in (2,3,5,7,11,13,17,19,23,29,31):
        c=l+(r-l)/d
        if at(p,c)!=0:return c
    raise ValueError('nonroot split exhausted')

def isolate(p,width=Q(1,128),maxroots=32):
    p=squarefree(p)
    if degree(p)<1:return []
    b=cauchy_bound(p)
    n=count(p,-b,b)
    if n>maxroots:raise ValueError('root cap')
    stack=[(-b,b,n,0)];out=[]
    while stack:
        l,r,k,h=stack.pop()
        if k==0:continue
        if h>150:raise ValueError('isolation depth cap')
        if k==1 and r-l<=width:out.append((l,r));continue
        c=nonroot_cut(p,l,r);a=count(p,l,c)
        if not 0<=a<=k:raise ValueError('root count inconsistency')
        stack.append((c,r,k-a,h+1));stack.append((l,c,a,h+1))
    return sorted(out)

def root_sign(p,q,interval):
    if q==ZERO:return 0
    if degree(q)==0:return sg(q[0])
    l,r=interval
    if count(p,l,r)!=1:raise ValueError('root_sign requires unique p root')
    if count(gcdp(p,q),l,r)==1:return 0
    for k in range(170):
        if at(q,l)!=0 and at(q,r)!=0 and count(q,l,r)==0:return sg(at(q,l))
        c=nonroot_cut(p,l,r)
        a=count(p,l,c)
        l,r=(l,c) if a==1 else (c,r)
    raise ValueError('root sign refinement exhausted')

def by_at(bivar,x):return trim(tuple(at(co,x) for co in bivar))

def normalize_bivar(raw):
    if type(raw) is not list or not 1<=len(raw)<=5:raise ValueError('bivariate coefficients')
    t=tuple(read_poly(p) for p in raw)
    while len(t)>1 and t[-1]==ZERO:t=t[:-1]
    if any(degree(p)>2 for p in t):raise ValueError('x degree >2')
    if len(t)-1>4:raise ValueError('y degree >4')
    return t

def bivar_derivative(p):
    if len(p)<=1:return (ZERO,)
    return tuple(scale(p[j],Q(j)) for j in range(1,len(p)))

def evaluate_y(p,y):
    acc=ZERO
    for co in reversed(p):acc=add(mul(acc,(y,)),co)
    return acc

def sylvester_rows(p,q,k):
    m,n=len(p)-1,len(q)-1
    if not 0<=k<min(m,n):raise ValueError('invalid subresultant index')
    top=n-k;bottom=m-k;D=m+n-k-1
    def row(p,shift):
        out=[ZERO]*(D+1)
        for j,v in enumerate(p):
            idx=D-(j+shift)
            if idx<0 or idx>D:raise ValueError('bad sylvester shift')
            out[idx]=v
        return out
    rows=[row(p,i) for i in range(top-1,-1,-1)] + [row(q,i) for i in range(bottom-1,-1,-1)]
    return rows

def det_dp(mat):
    n=len(mat)
    if n==0:return ONE
    if any(len(row)!=n for row in mat):raise ValueError('non-square')
    memo={}
    def rec(i,mask):
        if i==n:return ONE
        key=(i,mask)
        if key in memo:return memo[key]
        acc=ZERO;index=0
        for j in range(n):
            if mask>>j&1:continue
            if mat[i][j]!=ZERO:
                term=mul(mat[i][j],rec(i+1,mask|(1<<j)))
                acc=add(acc,neg(term) if index%2 else term)
            index+=1
        memo[key]=acc
        return acc
    return rec(0,0)

def subresultants(p,q,det=det_dp):
    m,n=len(p)-1,len(q)-1
    if m<1 or n<1:return []
    ret=[]
    for k in range(min(m,n)):
        rows=sylvester_rows(p,q,k);N=len(rows);D=len(rows[0])-1
        col0=list(range(N-1));coeffs=[]
        for j in range(k+1):
            col=col0+[D-j]
            v=det([[row[c] for c in col] for row in rows])
            coeffs.append(v)
        ret.append(tuple(coeffs))
    return ret

def sylvester_special_rank(p,q):
    # At a fixed rational x, source arguments are already Q[y] polynomials.
    m,n=degree(p),degree(q)
    if min(m,n)<1:return None
    D=m+n-1
    rows=[]
    for poly,shifts in ((p,n),(q,m)):
        for k in range(shifts-1,-1,-1):
            rr=[Q(0)]*(D+1)
            for j,v in enumerate(poly):rr[D-j-k]=v
            rows.append(rr)
    rank=0;col=0
    while rank<len(rows) and col<len(rows[0]):
        piv=next((i for i in range(rank,len(rows)) if rows[i][col]),None)
        if piv is None:col+=1;continue
        rows[rank],rows[piv]=rows[piv],rows[rank]
        factor=rows[rank][col]
        rows[rank]=[v/factor for v in rows[rank]]
        for i in range(rank+1,len(rows)):
            f=rows[i][col]
            if f:rows[i]=[a-f*b for a,b in zip(rows[i],rows[rank])]
        rank+=1;col+=1
    return m+n-rank

def canonical(obj):return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')

def typed_equal(a,b):
    if type(a)!=type(b):return False
    if type(a) is dict:return set(a)==set(b) and all(typed_equal(a[k],b[k]) for k in a)
    if type(a) is list:return len(a)==len(b) and all(typed_equal(x,y) for x,y in zip(a,b))
    return a==b
