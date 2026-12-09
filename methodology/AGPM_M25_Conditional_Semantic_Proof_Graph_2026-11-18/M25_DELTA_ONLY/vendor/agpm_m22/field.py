"""A small exact real algebraic field Q(alpha) of degree 2, 3 or 4.

Irreducibility is admitted ONLY with a verifiable irreducible mod-prime
certificate. This is a sufficient, not necessary, condition for irreducibility
in Q[t]. The chosen real embedding is a rational Sturm interval.
No numerical tolerance or floating-point operations occur in the proof path.
"""
from __future__ import annotations
from fractions import Fraction as Q
from itertools import product
from math import gcd, lcm
from agpm_m20 import algebra as a

PRIMES=(2,3,5,7,11,13,17,19,23,29,31,37,41,43,47)


def _mod_trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return tuple(p)


def _mod_rem(u,v,p):
    u=list(_mod_trim(u));v=list(_mod_trim(v))
    if v==[0]:raise ValueError('division by modular zero')
    iv=pow(v[-1],-1,p)
    while len(u)>=len(v) and u!=[0]:
        k=len(u)-len(v);c=u[-1]*iv%p
        for i in range(len(v)):u[i+k]=(u[i+k]-c*v[i])%p
        u=list(_mod_trim(u))
    return tuple(u)


def primitive_integer(f):
    # Normalization must be independent of the input's rational denominators.
    den=lcm(*(v.denominator for v in f))
    z=[int(v*den) for v in f]
    g=0
    for v in z:g=gcd(g,abs(v))
    if g==0:raise ValueError('zero minimal polynomial')
    z=[v//g for v in z]
    if z[-1]<0:z=[-v for v in z]
    return tuple(z)


def irreducible_mod_prime(f,prime):
    f=a.trim(f); d=a.degree(f)
    if type(prime) is not int or prime not in PRIMES or d not in (2,3,4):return False
    ints=primitive_integer(f)
    if ints[-1]%prime==0:return False
    fmod=tuple(z%prime for z in ints)
    # A polynomial of degree <=4 is irreducible precisely when it has
    # no monic factor with degree between 1 and floor(deg/2).
    for deg in range(1,d//2+1):
        for coefficients in product(range(prime),repeat=deg):
            g=tuple(coefficients)+(1,)
            if _mod_rem(fmod,g,prime)==(0,):return False
    return True


def choose_prime(f):
    for p in PRIMES:
        if irreducible_mod_prime(f,p):return p
    raise ValueError('NO_MODULAR_IRREDUCIBILITY_WITNESS')


class RealAlgebraicField:
    def __init__(self,minpoly,bracket,prime):
        p=a.monic(a.trim(minpoly)); d=a.degree(p)
        if d not in (2,3,4) or not irreducible_mod_prime(p,prime):
            raise ValueError('UNVERIFIED_REAL_MINIMAL_POLYNOMIAL')
        lo,hi=bracket
        if not lo<hi or a.at(p,lo)==0 or a.at(p,hi)==0 or a.count(p,lo,hi)!=1:
            raise ValueError('UNVERIFIED_REAL_EMBEDDING')
        self.p=p;self.d=d;self.bracket=(lo,hi);self.prime=prime
        self.zero=tuple(Q(0) for _ in range(d));self.one=(Q(1),)+(Q(0),)*(d-1)
        self._sign_cache={}

    def normalize(self,v):
        rem=a.divmodp(a.trim(v),self.p)[1]
        return tuple(rem[i] if i<len(rem) else Q(0) for i in range(self.d))

    def scalar(self,v):return (Q(v),)+(Q(0),)*(self.d-1)
    def add(self,u,v):return tuple(x+y for x,y in zip(u,v))
    def neg(self,u):return tuple(-x for x in u)
    def sub(self,u,v):return tuple(x-y for x,y in zip(u,v))
    def mul(self,u,v):return self.normalize(a.mul(a.trim(u),a.trim(v)))

    def inv(self,u):
        if u==self.zero:raise ZeroDivisionError('ZERO_FIELD_ELEMENT')
        r0,r1=self.p,a.trim(u)
        s0,s1=a.ZERO,a.ONE
        for _ in range(8):
            if r1==a.ZERO:break
            q,r=a.divmodp(r0,r1)
            r0,r1=r1,r
            s0,s1=s1,a.sub(s0,a.mul(q,s1))
        if a.degree(r0)!=0:raise ValueError('FIELD_INVERSE_NONTRIVIAL_GCD')
        return self.normalize(a.scale(s0,1/r0[0]))

    def div(self,u,v):return self.mul(u,self.inv(v))
    def from_x(self,p):return self.normalize(a.trim(p))
    def sign(self,u):
        if u==self.zero:return 0
        if u not in self._sign_cache:
            t=a.trim(u)
            self._sign_cache[u]=a.root_sign(self.p,t,self.bracket)
        return self._sign_cache[u]
    def read(self,j):
        if type(j) is not list or len(j)!=self.d:return self._bad_value()
        u=tuple(a.rat(c) for c in j)
        return u
    @staticmethod
    def _bad_value():raise ValueError('BAD_FIELD_ELEMENT')
    def enc(self,u):return [str(v) for v in u]

    # Dense K[y] univariate polynomials.
    def polytrim(self,p):
        p=list(p)
        while len(p)>1 and p[-1]==self.zero:p.pop()
        return tuple(p) if p else (self.zero,)
    def deg(self,p):return -1 if p==(self.zero,) else len(p)-1
    def padd(self,p,q):
        return self.polytrim(tuple(self.add(p[i] if i<len(p) else self.zero,q[i] if i<len(q) else self.zero) for i in range(max(len(p),len(q)))))
    def pneg(self,p):return tuple(self.neg(v) for v in p)
    def psub(self,p,q):return self.padd(p,self.pneg(q))
    def pscale(self,p,z):return self.polytrim(tuple(self.mul(c,z) for c in p))
    def pmul(self,p,q):
        v=[self.zero]*(len(p)+len(q)-1)
        for i,x in enumerate(p):
            for j,y in enumerate(q):
                v[i+j]=self.add(v[i+j],self.mul(x,y))
        return self.polytrim(v)
    def peval(self,p,y):
        z=self.zero
        for v in reversed(p):z=self.add(self.mul(z,self.scalar(y)),v)
        return z
    def deriv(self,p):return self.polytrim(tuple(self.mul(p[i],self.scalar(i)) for i in range(1,len(p))))
    def pdivmod(self,p,q):
        if self.deg(q)<0:raise ZeroDivisionError('DIVIDE_BY_ZERO_FIBER')
        r=self.polytrim(p);v=[self.zero]*max(1,len(p)-len(q)+1)
        for _ in range(max(2,len(p)+1)):
            if self.deg(r)<self.deg(q):break
            k=self.deg(r)-self.deg(q);c=self.div(r[-1],q[-1])
            v[k]=self.add(v[k],c)
            term=(self.zero,)*k+tuple(self.mul(c,x) for x in q)
            r=self.psub(r,term)
        if self.deg(r)>=self.deg(q):raise ValueError('FIBER_DIVISION_STALLED')
        return self.polytrim(v),r
    def pmonic(self,p):return self.pscale(p,self.inv(p[-1])) if self.deg(p)>=0 else (self.zero,)
    def gcd(self,p,q):
        for _ in range(15):
            if self.deg(q)<0:return self.pmonic(p)
            _,r=self.pdivmod(p,q)
            p,q=q,r
        raise ValueError('FIBER_GCD_BUDGET')
    def squarefree(self,p):
        if self.deg(p)<=0:return (self.one,)
        g=self.gcd(p,self.deriv(p));q,r=self.pdivmod(p,g)
        if self.deg(r)>=0:raise ValueError('FIBER_SQUAREFREE_NOT_EXACT')
        return self.pmonic(q)
    def sturm(self,p):
        p=self.squarefree(p)
        if self.deg(p)<1:return [p]
        r=[p,self.deriv(p)]
        for _ in range(15):
            _,z=self.pdivmod(r[-2],r[-1]);z=self.pneg(z)
            if self.deg(z)<0:break
            r.append(z)
        return r
    def variations(self,seq,y=None,side=None):
        vals=[]
        for z in seq:
            if side is None:t=self.sign(self.peval(z,y))
            else:
                t=self.sign(z[-1])
                if side=='-inf' and self.deg(z)%2:t=-t
            if t:vals.append(t)
        return sum(u!=v for u,v in zip(vals,vals[1:]))
    def count(self,p,l=None,r=None):
        if self.deg(p)<1:return 0
        if l is not None and self.peval(p,l)==self.zero:raise ValueError('Y_LEFT_ENDPOINT_ROOT')
        if r is not None and self.peval(p,r)==self.zero:raise ValueError('Y_RIGHT_ENDPOINT_ROOT')
        seq=self.sturm(p)
        return self.variations(seq,l,side='-inf' if l is None else None)-self.variations(seq,r,side='+inf' if r is None else None)
    def bound(self,p):
        if self.deg(p)<1:return Q(1)
        u=self.inv(p[-1]);A=max(abs(v) for v in self.bracket)
        size=max((sum(abs(v)*A**i for i,v in enumerate(self.mul(c,u))) for c in p[:-1]),default=Q(0))
        return Q(2+size.numerator//size.denominator)
    def cut(self,p,l,r):
        for den in (2,3,5,7,11,13,17,19,23):
            t=l+(r-l)/den
            if self.peval(p,t)!=self.zero:return t
        raise ValueError('NO_SAFE_VERTICAL_CUT')
    def isolate(self,p,width=Q(1,64),maxroots=14):
        p=self.squarefree(p)
        if self.deg(p)<1:return []
        B=self.bound(p);n=self.count(p,-B,B)
        if n>maxroots:raise ValueError('Y_ROOT_CAP')
        stack=[(-B,B,n,0)];ans=[]
        while stack:
            l,r,k,depth=stack.pop()
            if k==0:continue
            if depth>96:raise ValueError('Y_ISOLATION_BUDGET')
            if k==1 and r-l<=width:ans.append((l,r));continue
            t=self.cut(p,l,r);j=self.count(p,l,t)
            if not 0<=j<=k:raise ValueError('Y_SPLIT_COUNT_INCONSISTENT')
            stack.extend(((t,r,k-j,depth+1),(l,t,j,depth+1)))
        return sorted(ans)
    def root_sign(self,p,f,interval):
        if self.deg(f)<0:return 0
        if self.deg(f)==0:return self.sign(f[0])
        l,r=interval
        if self.count(p,l,r)!=1:raise ValueError('ROOT_SIGN_UNISOLATED_Y')
        g=self.gcd(p,f)
        if self.deg(g)>=1 and self.count(g,l,r)==1:return 0
        for _ in range(90):
            if self.peval(f,l)!=self.zero and self.peval(f,r)!=self.zero and self.count(f,l,r)==0:
                return self.sign(self.peval(f,l))
            t=self.cut(p,l,r);j=self.count(p,l,t)
            l,r=(l,t) if j==1 else (t,r)
        raise ValueError('Y_SIGN_PRECISION_BUDGET')
    def from_bivar(self,p):return self.polytrim(tuple(self.from_x(v) for v in p))
    def encpoly(self,p):return [self.enc(c) for c in p]
