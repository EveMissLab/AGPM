"""Exact Q(alpha), alpha a chosen root of irreducible rational quadratic.

Canonical alpha^2 + b*alpha + c = 0.  All operations use Fraction.
Sign oracle resolves embedding by a rational Sturm-isolating interval.
No floats, numerical approximations, or generic algebraic-field claims.
"""
from __future__ import annotations
from fractions import Fraction as Q
from math import isqrt
from functools import lru_cache
from agpm_m20 import algebra as a

ZERO=(Q(0),Q(0))
ONE=(Q(1),Q(0))
Y=(Q(0),Q(1))


def rational_square(q):
    if q < 0:return False
    return isqrt(q.numerator)**2==q.numerator and isqrt(q.denominator)**2==q.denominator

class Quadratic:
    def __init__(self, poly, bracket):
        poly=a.trim(poly)
        if a.degree(poly)!=2:raise ValueError('MINPOLY_NOT_QUADRATIC')
        p=a.monic(poly);c,b,_=p
        D=b*b-4*c
        if D<=0 or rational_square(D):raise ValueError('MINPOLY_NOT_IRREDUCIBLE_REAL')
        lo,hi=bracket
        if not lo<hi or a.at(p,lo)==0 or a.at(p,hi)==0 or a.count(p,lo,hi)!=1:
            raise ValueError('INVALID_QUADRATIC_EMBEDDING')
        self.p=p;self.b=b;self.c=c;self.bracket=(lo,hi)
        self._sign_cache={}

    def from_x_poly(self,co):
        t=a.trim(co)
        if len(t)>3:raise ValueError('X_POLY_DEGREE_EXCEEDED')
        aa=t[2] if len(t)>2 else Q(0)
        return ((t[0] if t else Q(0))-self.c*aa,(t[1] if len(t)>1 else Q(0))-self.b*aa)

    def rat(self,q):return (q,Q(0))
    def add(self,u,v):return (u[0]+v[0],u[1]+v[1])
    def neg(self,u):return (-u[0],-u[1])
    def sub(self,u,v):return self.add(u,self.neg(v))
    def mul(self,u,v):
        q=u[1]*v[1]
        return (u[0]*v[0]-self.c*q,u[0]*v[1]+u[1]*v[0]-self.b*q)
    def inv(self,u):
        # (u0+u1*a)(u0-b*u1-u1*a)=norm, valid in an irreducible quadratic field
        norm=u[0]*u[0]-self.b*u[0]*u[1]+self.c*u[1]*u[1]
        if norm==0:raise ZeroDivisionError('ZERO_ALGEBRAIC_COEFFICIENT')
        return ((u[0]-self.b*u[1])/norm,-u[1]/norm)
    def div(self,u,v):return self.mul(u,self.inv(v))
    def sign(self,u):
        if u in self._sign_cache:return self._sign_cache[u]
        ans=a.root_sign(self.p,a.trim(u),self.bracket) if u[1] else a.sg(u[0])
        self._sign_cache[u]=ans
        return ans
    def to_json(self,u):return [str(u[0]),str(u[1])]
    def from_json(self,j):
        if type(j) is not list or len(j)!=2:raise ValueError('INVALID_QALPHA_VALUE')
        return (a.rat(j[0]),a.rat(j[1]))

    # polynomials K[y] are ascending tuples of quadratic-field elements
    def trim(self,p):
        t=list(p)
        while len(t)>1 and t[-1]==ZERO:t.pop()
        return tuple(t) if t else (ZERO,)
    def degree(self,p):return -1 if p==(ZERO,) else len(p)-1
    def addp(self,p,q):return self.trim(tuple(self.add(p[i] if i<len(p) else ZERO,q[i] if i<len(q) else ZERO) for i in range(max(len(p),len(q)))))
    def negp(self,p):return tuple(self.neg(x) for x in p)
    def subp(self,p,q):return self.addp(p,self.negp(q))
    def scalep(self,p,s):return self.trim(tuple(self.mul(v,s) for v in p))
    def mulp(self,p,q):
        z=[ZERO]*(len(p)+len(q)-1)
        for i,v in enumerate(p):
            if v==ZERO:continue
            for j,w in enumerate(q):
                if w!=ZERO:z[i+j]=self.add(z[i+j],self.mul(v,w))
        return self.trim(z)
    def at(self,p,y):
        ans=ZERO
        for v in reversed(p):ans=self.add(self.mul(ans,self.rat(y)),v)
        return ans
    def deriv(self,p):return self.trim(tuple(self.mul(p[i],self.rat(Q(i))) for i in range(1,len(p))))
    def divmodp(self,p,q):
        if self.degree(q)<0:raise ZeroDivisionError('DIVIDE_BY_ZERO_POLYNOMIAL')
        rem=self.trim(p);quot=[ZERO]*max(1,len(p)-len(q)+1)
        for _ in range(max(1,len(p)-len(q)+2)):
            if self.degree(rem)<self.degree(q):break
            delta=self.degree(rem)-self.degree(q);w=self.div(rem[-1],q[-1]);quot[delta]=w
            term=(ZERO,)*delta+tuple(self.mul(w,v) for v in q)
            rem=self.subp(rem,term)
        if self.degree(rem)>=self.degree(q):raise ValueError('DIVISION_INVARIANT_FAILED')
        return self.trim(quot),rem
    def monic(self,p):return self.scalep(p,self.inv(p[-1])) if self.degree(p)>=0 else (ZERO,)
    def gcd(self,p,q):
        for _ in range(24):
            if self.degree(q)<0:return self.monic(p)
            _,r=self.divmodp(p,q);p,q=q,r
        raise ValueError('GCD_BUDGET')
    def squarefree(self,p):
        if self.degree(p)<=0:return (ONE,)
        g=self.gcd(p,self.deriv(p));q,r=self.divmodp(p,g)
        if self.degree(r)>=0:raise ValueError('NONEXACT_SQUAREFREE')
        return self.monic(q)
    def sturm(self,p):
        p=self.squarefree(p)
        if self.degree(p)<1:return [p]
        seq=[p,self.deriv(p)]
        for _ in range(24):
            _,r=self.divmodp(seq[-2],seq[-1]);r=self.negp(r)
            if self.degree(r)<0:break
            # positive rational scaling is optional; preserve Sturm signs
            seq.append(r)
            if len(seq)>24:raise ValueError('STURM_CHAIN_TOO_LONG')
        return seq
    def variation(self,seq,y=None,at_inf=None):
        signs=[]
        for p in seq:
            if at_inf is None:sign=self.sign(self.at(p,y))
            else:
                sign=self.sign(p[-1])
                if at_inf=='-inf' and self.degree(p)%2:sign=-sign
            if sign:signs.append(sign)
        return sum(s!=t for s,t in zip(signs,signs[1:]))
    def count(self,p,left=None,right=None):
        if self.degree(p)<1:return 0
        if left is not None and self.at(p,left)==ZERO:raise ValueError('LEFT_ENDPOINT_IS_ROOT')
        if right is not None and self.at(p,right)==ZERO:raise ValueError('RIGHT_ENDPOINT_IS_ROOT')
        seq=self.sturm(p)
        return self.variation(seq,left,at_inf='-inf' if left is None else None)-self.variation(seq,right,at_inf='+inf' if right is None else None)
    def bound(self,p):
        if self.degree(p)<1:return Q(1)
        u=self.inv(p[-1]);A=max(abs(x) for x in self.bracket)
        bounds=[]
        for c in p[:-1]:
            v=self.mul(c,u);bounds.append(abs(v[0])+abs(v[1])*A)
        maxv=max(bounds,default=Q(0));return Q(2+maxv.numerator//maxv.denominator)
    def cut(self,p,l,r):
        for den in (2,3,5,7,11,13,17,23):
            mid=l+(r-l)/den
            if self.at(p,mid)!=ZERO:return mid
        raise ValueError('CANNOT_FIND_SAFE_CUT')
    def isolate(self,p,width=Q(1,64),maxroots=14):
        p=self.squarefree(p)
        if self.degree(p)<1:return []
        B=self.bound(p);num=self.count(p,-B,B)
        if num>maxroots:raise ValueError('VERTICAL_ROOT_BUDGET')
        stack=[(-B,B,num,0)];ans=[]
        while stack:
            l,r,n,d=stack.pop()
            if n==0:continue
            if d>96:raise ValueError('ALGEBRAIC_VERTICAL_ISOLATION_BUDGET')
            if n==1 and r-l<=width:ans.append((l,r));continue
            c=self.cut(p,l,r);v=self.count(p,l,c)
            if not 0<=v<=n:raise ValueError('INVALID_ROOT_SPLIT')
            stack.append((c,r,n-v,d+1));stack.append((l,c,v,d+1))
        return sorted(ans)
    def root_sign(self,p,f,interval):
        if self.degree(f)<0:return 0
        if self.degree(f)==0:return self.sign(f[0])
        l,r=interval
        if self.count(p,l,r)!=1:raise ValueError('ROOT_SIGN_REQUIRES_ISOLATED_ROOT')
        gcd=self.gcd(p,f)
        if self.degree(gcd)>0 and self.count(gcd,l,r)==1:return 0
        for _ in range(85):
            if self.at(f,l)!=ZERO and self.at(f,r)!=ZERO and self.count(f,l,r)==0:
                return self.sign(self.at(f,l))
            mid=self.cut(p,l,r);k=self.count(p,l,mid)
            l,r=(l,mid) if k==1 else (mid,r)
        raise ValueError('ALGEBRAIC_Y_SIGN_BUDGET')
    def from_source(self,p):return self.trim(tuple(self.from_x_poly(c) for c in p))
    def encode_poly(self,p):return [self.to_json(v) for v in p]
