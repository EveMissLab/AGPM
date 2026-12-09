"""UNTRUSTED M14 generator-side exact sparse rational polynomial algebra.

The independent checker intentionally does not import this module.
"""
from __future__ import annotations
from fractions import Fraction as Q


def _bound(p, *, max_terms=2000, max_degree=20, max_bits=1024):
    if len(p) > max_terms:
        raise ValueError('POLY_TERM_BUDGET')
    for exp, coeff in p.items():
        if sum(exp) > max_degree or abs(coeff.numerator).bit_length() > max_bits or coeff.denominator.bit_length() > max_bits:
            raise ValueError('POLY_DEGREE_OR_BITS_BUDGET')
    return p


def load(items, n):
    if type(items) is not list or len(items)>40:
        raise ValueError('BAD_POLY_LENGTH')
    out = {}
    prev = None
    for t in items:
        if type(t) is not dict or set(t)!= {'exp','coeff'}:
            raise ValueError('BAD_TERM')
        exp = t['exp']; s=t['coeff']
        if type(exp) is not list or len(exp)!=n or any(type(x) is not int or x<0 or x>6 for x in exp):
            raise ValueError('BAD_EXP')
        if type(s) is not str or len(s)>130:
            raise ValueError('BAD_COEFF')
        c = Q(s)
        if str(c)!=s or not c or c.numerator.bit_length()>192 or c.denominator.bit_length()>192:
            raise ValueError('NONCANONICAL_COEFF')
        key = tuple(exp)
        if prev is not None and key <= prev:
            raise ValueError('UNSORTED_OR_DUPLICATE')
        prev = key
        out[key] = c
    return _bound(out,max_terms=40,max_degree=6,max_bits=192)


def dump(p):
    return [{'exp':list(e),'coeff':str(c)} for e,c in sorted(p.items()) if c]


def const(v,n):
    v=Q(v)
    return {tuple([0]*n):v} if v else {}


def var(i,n):
    z=[0]*n;z[i]=1
    return {tuple(z):Q(1)}


def add(a,b):
    out=dict(a)
    for e,c in b.items():
        out[e]=out.get(e,Q(0))+c
        if not out[e]:del out[e]
    return _bound(out)


def scale(a,c):
    return _bound({e:c*v for e,v in a.items() if c*v})


def mul(a,b):
    if not a or not b:return {}
    out={}
    for e,c in a.items():
        for f,d in b.items():
            h=tuple(x+y for x,y in zip(e,f))
            out[h]=out.get(h,Q(0))+c*d
            if not out[h]:del out[h]
        _bound(out)
    return _bound(out)


def powp(a,n,k):
    if type(k) is not int or not 0<=k<=20:raise ValueError('POWER_LIMIT')
    out=const(1,n)
    while k:
        if k&1:out=mul(out,a)
        k//=2
        if k:a=mul(a,a)
    return out


def compose(h,images,n):
    k=len(images);out={}
    for ex,c in h.items():
        term=const(c,n)
        for j,power in enumerate(ex):
            if power:term=mul(term,powp(images[j],n,power))
        out=add(out,term)
    return out


def evalp(a,pt):
    return sum((c*__import__('math').prod(v**d for v,d in zip(pt,ex)) for ex,c in a.items()),Q(0))


def sos(squares,n):
    if type(squares) is not list or len(squares)>8:raise ValueError('SOS_SHAPE')
    out={}
    for t in squares:
        if type(t) is not dict or set(t)!= {'weight','poly'}:raise ValueError('SOS_TERM_SHAPE')
        w=Q(t['weight']);f=load(t['poly'],n)
        if type(t['weight']) is not str or str(w)!=t['weight'] or w<=0:
            raise ValueError('SOS_WEIGHT')
        out=add(out,scale(mul(f,f),w))
    return out
