"""Exact sparse Q[x_0,..,x_{n-1}] arithmetic and tensor Bernstein bounds.

This elementary arithmetic and the Bernstein enclosure lemma form the
explicit shared trust base of the M23 producer and independent checker.
"""
from __future__ import annotations
from fractions import Fraction as F
from itertools import product
from math import comb
import json,hashlib

SCHEMA='agpm-m23-parametric-fiber-source-v1'
OPS={'lt','le'}


def exact(obj,keys):
    if type(obj) is not dict or set(obj)!=set(keys):raise ValueError('BAD_KEYS:'+','.join(sorted(set(keys))))


def q(s):
    if type(s) is not str or not 1<=len(s)<=180:raise ValueError('RATIONAL_STRING_REQUIRED')
    v=F(s)
    if str(v)!=s or v.numerator.bit_length()>160 or v.denominator.bit_length()>160:
        raise ValueError('NONCANONICAL_OR_OVERBUDGET_RATIONAL')
    return v


def encoded(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')


def sha(obj):return hashlib.sha256(encoded(obj)).hexdigest()


def parsepoly(raw,n,source=True):
    if type(raw) is not list or len(raw)>24:raise ValueError('POLYNOMIAL_TERM_LIMIT')
    out={};last=None
    for row in raw:
        if type(row) is not list or len(row)!=n+1:raise ValueError('POLYNOMIAL_TERM_SCHEMA')
        ex=tuple(row[:-1]);c=q(row[-1])
        if any(type(k) is not int or not 0<=k<=6 for k in ex) or sum(ex)>(2 if source else 8):
            raise ValueError('POLYNOMIAL_DEGREE_LIMIT')
        if c==0 or (last is not None and ex<=last):raise ValueError('POLYNOMIAL_NOT_CANONICAL')
        out[ex]=c;last=ex
    return out


def enc(p):return [list(k)+[str(v)] for k,v in sorted(p.items()) if v]


def add(p,r):
    d=p.copy()
    for k,c in r.items():d[k]=d.get(k,F(0))+c
    return {k:v for k,v in d.items() if v}


def scale(p,c):return {k:v*c for k,v in p.items() if v*c}


def sub(p,r):return add(p,scale(r,-1))


def mul(p,r):
    d={}
    for k,v in p.items():
        for j,w in r.items():
            t=tuple(a+b for a,b in zip(k,j))
            d[t]=d.get(t,F(0))+v*w
    return {k:v for k,v in d.items() if v}


def const(n,c):return {(0,)*n:F(c)} if c else {}


def evalpoly(p,point):return sum((c*__import__('math').prod(x**e for x,e in zip(point,k)) for k,c in p.items()),F(0))


def relation(v,op):return v<0 if op=='lt' else v<=0


def parse(source):
    exact(source,('schema','source_id','base_axes','grid_axes','z_interval','base_atoms','z_atoms'))
    if source['schema']!=SCHEMA or type(source['source_id']) is not str or not 1<=len(source['source_id'])<=65 or not source['source_id'].isascii() or not source['source_id'].replace('_','').isalnum():
        raise ValueError('SOURCE_SCHEMA_OR_ID')
    ba=source['base_axes'];gr=source['grid_axes']
    if type(ba) is not list or not 2<=len(ba)<=3 or type(gr) is not list or len(gr)!=len(ba):raise ValueError('BASE_DIMENSION')
    n=len(ba);axes=[];grids=[]
    for ax,g in zip(ba,gr):
        if type(ax) is not list or len(ax)!=2 or type(g) is not list or not 2<=len(g)<=5:raise ValueError('GRID_SHAPE')
        l,u=map(q,ax);points=tuple(q(x) for x in g)
        if not l<u or points[0]!=l or points[-1]!=u or any(a>=b for a,b in zip(points,points[1:])):
            raise ValueError('GRID_NOT_FULL_CLOSED_COVER')
        axes.append((l,u));grids.append(points)
    if __import__('math').prod(len(g)-1 for g in grids)>32:raise ValueError('GRID_CELL_BUDGET')
    zd=source['z_interval']
    if type(zd) is not list or len(zd)!=2:raise ValueError('Z_INTERVAL_SHAPE')
    zl,zu=map(q,zd)
    if not zl<zu:raise ValueError('Z_INTERVAL_EMPTY')
    bases=source['base_atoms'];zs=source['z_atoms']
    if type(bases) is not list or len(bases)>3 or type(zs) is not list or len(zs)>3:
        raise ValueError('ATOM_COUNT')
    baserows=[];zrows=[]
    for item in bases:
        exact(item,('p','op'))
        if item['op'] not in OPS:raise ValueError('INVALID_BASE_OP')
        baserows.append((parsepoly(item['p'],n),item['op']))
    for item in zs:
        exact(item,('a','b','op'))
        if item['op'] not in OPS:raise ValueError('INVALID_Z_OP')
        zrows.append((parsepoly(item['a'],n),parsepoly(item['b'],n),item['op']))
    return n,tuple(axes),tuple(grids),(zl,zu),baserows,zrows


def tiles(grids):
    for ii in product(*(range(len(g)-1) for g in grids)):
        yield tuple((grids[j][k],grids[j][k+1]) for j,k in enumerate(ii))


def signed_test(p,rel):
    if rel not in ('<','<=','>','>=','=='):raise ValueError('BAD_SIGN_TEST')
    return {'poly':enc(p),'rel':rel}


def bernstein(p,tile):
    """Full tensor Bernstein coefficient interval using exact power expansion.

    On x_i=l_i+(u_i-l_i)t_i, [0,1]^n: b_k =
      sum_{j<=k} power_j prod_i C(k_i,j_i)/C(d_i,j_i).
    """
    n=len(tile)
    if not p:return F(0),F(0)
    deg=tuple(max(k[i] for k in p) for i in range(n))
    if __import__('math').prod(d+1 for d in deg)>2401:raise ValueError('BERNSTEIN_COEFFICIENT_BUDGET')
    power={}
    for ex,c in p.items():
        for j in product(*(range(t+1) for t in ex)):
            z=c
            for e,k,(lo,hi) in zip(ex,j,tile):z*=comb(e,k)*lo**(e-k)*(hi-lo)**k
            power[j]=power.get(j,F(0))+z
    out=[]
    for h in product(*(range(d+1) for d in deg)):
        b=F(0)
        for k,c in power.items():
            if all(a<=z for a,z in zip(k,h)):
                weight=F(1)
                for a,z,d in zip(k,h,deg):weight*=F(comb(z,a),comb(d,a))
                b+=c*weight
        out.append(b)
    return min(out),max(out)


def proves(l,u,rel,desired):
    if type(desired) is not bool:raise ValueError('BAD_PROOF_FLAG')
    yes={'<':u<0,'<=':u<=0,'>':l>0,'>=':l>=0,'==':l==0 and u==0}[rel]
    no={'<':l>=0,'<=':l>0,'>':u<=0,'>=':u<0,'==':l>0 or u<0}[rel]
    return yes if desired else no


def tile_enc(t):return [[str(l),str(r)] for l,r in t]
