"""Determinantal subresultants in Q[x], bounded well-oriented CAD projection.

Producer uses determinant DP from algebra; checker uses an unrelated
column-oriented determinant recurrence in independent_checker.py.
"""
from __future__ import annotations
from . import algebra as a
from .source import Unresolved
from fractions import Fraction as Q
from itertools import combinations
from math import gcd


def make_pairs(polys):
    out=[]
    for i,p in enumerate(polys):
        if len(p)>2:
            out.append(('SELF_DERIVATIVE',i,None,p,a.bivar_derivative(p)))
    for i,j in combinations(range(len(polys)),2):
        if len(polys[i])>1 and len(polys[j])>1:
            out.append(('PAIR',i,j,polys[i],polys[j]))
    return out

def projection(polys,dx,dy,subres_func=a.subresultants):
    factors={};ledger=[]
    def add(poly):
        if a.degree(poly)>0:
            n=a.monic(poly)
            factors[tuple(n)]=n
    for poly in polys:
        for c in poly:add(c)
        for bound in dy[:2]:
            if bound is not None:
                v=a.evaluate_y(poly,bound)
                if v!=a.ZERO:add(v)
                # P(x,bound) identically zero: a structurally persistent boundary
                # root is allowed only if discriminant/resultant stays nonzero.
    for bound in dx[:2]:
        if bound is not None:add((-bound,Q(1)))
    for typ,i,j,p,q in make_pairs(polys):
        seq=subres_func(p,q)
        if not seq or seq[0][0]==a.ZERO:
            raise Unresolved('GENERIC_ZERO_RESULTANT_OR_DISCRIMINANT')
        for level in seq:
            for cc in level:add(cc)
        ledger.append({'kind':typ,'first':i,'second':j,
                       'degree_y':[len(p)-1,len(q)-1],
                       'coefficients':[[a.enc(co) for co in level] for level in seq]})
    ordered=sorted(factors.values(),key=lambda p:(a.degree(p),tuple(p)))
    if len(ordered)>70 or sum(a.degree(q) for q in ordered)>45:
        raise Unresolved('PROJECTION_FACTORS_BUDGET')
    product=a.ONE
    for f in ordered:product=a.mul(product,f)
    square=a.squarefree(product)
    if a.degree(square)>20:raise Unresolved('PROJECTION_DEGREE_BUDGET')
    return ordered,square,ledger

def rational_critical_roots(p,cap=12):
    if a.degree(p)<1:return []
    total=a.count(p)
    if total>cap:raise Unresolved('BASE_REAL_ROOT_COUNT_BUDGET')
    roots=set()
    for den in range(1,13):
        for num in range(-16*den,16*den+1):
            if gcd(abs(num),den)>1:continue
            q=Q(num,den)
            if a.at(p,q)==0:roots.add(q)
    roots=sorted(roots)
    if len(roots)!=total:raise Unresolved('NONRATIONAL_OR_OUT_OF_BUDGET_X_CRITICAL_ROOT')
    return roots
