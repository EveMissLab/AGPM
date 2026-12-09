"""Untrusted factor witnesses are accepted only by exact coefficient identity.

A certificate may contain decompositions, but every multiplication is
independently recomputed from the original source; distinct normalized
factors are then subjected to nonzero resultant/discriminant projection.
"""
from __future__ import annotations
from fractions import Fraction as Q
from agpm_m20 import algebra as a


def btrim(v):
    v=list(v)
    while len(v)>1 and v[-1]==a.ZERO:v.pop()
    return tuple(v) if v else (a.ZERO,)

def bmul(u,v):
    out=[a.ZERO]*(len(u)+len(v)-1)
    for i,x in enumerate(u):
        for j,y in enumerate(v):out[i+j]=a.add(out[i+j],a.mul(x,y))
    return btrim(out)

def bscale(u,s):return btrim(tuple(a.scale(x,s) for x in u))

def bcanon(u):
    u=btrim(u)
    if u==(a.ZERO,):return u,Q(1)
    scalar=u[-1][-1]
    return bscale(u,1/scalar),scalar

def bad():raise ValueError('BAD_FACTOR_WITNESS')

def witness(source_polys,hints):
    if type(hints) is not list or len(hints)!=len(source_polys):bad()
    table={};per_atom=[]
    for p,entry in zip(source_polys,hints):
        if type(entry) is not dict or set(entry)!={'unit','factors'}:bad()
        unit=a.rat(entry['unit']);rows=entry['factors']
        if type(rows) is not list or len(rows)>5:bad()
        if unit==0 and (rows or p!=(a.ZERO,)):bad()
        if unit!=0 and not rows and p!=(a.ONE,) and p!=(a.ZERO,):
            # Constant polynomial may be represented as unit with zero factors.
            if len(p)!=1 or a.degree(p[0])>0 or p[0][0]!=unit:bad()
        candidate=(a.ONE,)
        local=[]
        for item in rows:
            if type(item) is not dict or set(item)!={'coeffs','power'}:bad()
            t=a.normalize_bivar(item['coeffs']);power=item['power']
            if type(power) is not int or not 1<=power<=4:bad()
            if t==(a.ZERO,):bad()
            normal,scalar=bcanon(t)
            if normal!=t:raise ValueError('NONMONIC_FACTOR_CERTIFICATE')
            name=tuple(tuple(x) for x in normal)
            table[name]=normal
            local.append((normal,power))
            for _ in range(power):candidate=bmul(candidate,normal)
        if unit!=0:candidate=bscale(candidate,unit)
        else:candidate=(a.ZERO,)
        if candidate!=p:raise ValueError('FACTOR_IDENTITY_NOT_EQUAL_TO_SOURCE')
        per_atom.append(local)
    if len(table)>6:raise ValueError('MAX_DISTINCT_FACTORS_EXCEEDED')
    factors=sorted(table.values(),key=lambda u:(len(u), tuple(tuple(v) for v in u)))
    # The projected family is the squarefree support of original source zeros.
    # Multiplicity and unit signs remain attached to the ORIGINAL formula.
    return factors


def constant_y_squarefree(raw):
    """Canonical Yun squarefree decomposition for rational Q[y] only."""
    if any(a.degree(x)>0 for x in raw):return None
    p=a.trim(tuple(x[0] for x in raw))
    if a.degree(p)<1:return None
    lead=p[-1]
    f=a.monic(p);g=a.gcdp(f,a.derivative(f));w=a.exact_div(f,g)
    rows=[];multiplicity=1
    while a.degree(w)>0:
        z=a.gcdp(w,g)
        h=a.exact_div(w,z)
        if a.degree(h)>0:
            h=a.monic(h)
            rows.append({'coeffs':[[str(v)] for v in h],'power':multiplicity})
        w=z;g=a.exact_div(g,z)
        multiplicity+=1
        if multiplicity>5:raise ValueError('SQUAREFREE_Y_UNSUPPORTED_MULTIPLICITY')
    return {'unit':str(lead),'factors':rows}


def default_hints(polys):
    out=[]
    for p in polys:
        if p==(a.ZERO,):out.append({'unit':'0','factors':[]});continue
        if len(p)==1 and a.degree(p[0])==0:
            out.append({'unit':str(p[0][0]),'factors':[]});continue
        sq=constant_y_squarefree(p)
        if sq is not None:out.append(sq);continue
        f,z=bcanon(p)
        out.append({'unit':str(z),'factors':[{'coeffs':[a.enc(x) for x in f],'power':1}]})
    return out
