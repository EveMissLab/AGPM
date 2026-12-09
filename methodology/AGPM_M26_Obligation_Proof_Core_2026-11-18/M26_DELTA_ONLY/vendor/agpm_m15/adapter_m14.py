"""Untrusted 1D M14 polynomial-projection source adapter.

Converts M14 dimension-1 inclusion statement into an M15 FORALL formula.
Not a validation of pre-existing M14 SOS receipts.
"""
from __future__ import annotations
import hashlib
from fractions import Fraction as Q
from .producer import produce,canon,q,add,mul,trim,parse_source


def terms(rows):
    if type(rows) is not list or len(rows)>40:raise ValueError('M14_POLY_TERMS')
    prev=-1;coeff=[Q(0)]
    for z in rows:
        if type(z) is not dict or set(z)!={'exp','coeff'}:raise ValueError('M14_TERM_KEYS')
        ex=z['exp']
        if type(ex) is not list or len(ex)!=1 or type(ex[0]) is not int or not 0<=ex[0]<=12 or ex[0]<=prev:raise ValueError('M14_EXPONENT')
        prev=ex[0];v=q(z['coeff'])
        if not v:raise ValueError('M14_ZERO_NONCANONICAL')
        if len(coeff)<=ex[0]:coeff.extend([Q(0)]*(ex[0]+1-len(coeff)))
        coeff[ex[0]]=v
    return trim(coeff)


def compose(p,F):
    acc=(Q(0),)
    for v in reversed(p):acc=add(mul(acc,F),(v,))
    return acc


def convert_source(m14):
    if type(m14) is not dict or set(m14)!={'schema','source_id','theory','scope','dimension','source_constraints','projection','target_constraints'}:raise ValueError('M14_SOURCE_KEYS')
    if m14['schema']!='agpm-m14-semi-source-v1' or m14['theory']!='REAL_SEMIALGEBRAIC' or m14['scope']!='ALL_REAL_VECTORS' or type(m14['dimension']) is not int or m14['dimension']!=1:raise ValueError('M14_SCOPE_NOT_1D')
    name=m14['source_id']
    if type(name) is not str or not name.isascii() or not name.replace('_','').isalnum() or not 1<=len(name)<=59:raise ValueError('M14_NAME')
    projections=m14['projection'];g=m14['source_constraints'];h=m14['target_constraints']
    if type(projections) is not list or len(projections)!=1 or type(g) is not list or type(h) is not list or len(h)<1 or len(g)+len(h)>4:
        raise ValueError('M14_LIMITED_UNARY_SHAPE')
    F=terms(projections[0])
    if len(F)-1>3:raise ValueError('PROJECTION_DEGREE')
    src=[terms(p) for p in g]
    target=[compose(terms(p),F) for p in h]
    if any(len(p)>7 for p in src+target):raise ValueError('COMPOSED_DEGREE_LIMIT')
    rows=[{'coeffs':[str(v) for v in p],'relation':'>='} for p in src+target]
    node_src={'all':[{'atom':i} for i in range(len(src))]} if src else None
    node_dst={'all':[{'atom':i} for i in range(len(src),len(rows))]}
    node={'any':[{'not':node_src},node_dst]} if node_src else node_dst
    result={'schema':'agpm-m15-univariate-source-v1','source_id':'M14_'+name,'variable':'x',
            'domain':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
            'atoms':rows,'formula':node,'quantifier':'FORALL'}
    parse_source(result)
    return result


def produce_bridge(m14):
    return {'schema':'agpm-m15-m14-unary-adapter-v1','m14_source':m14,
            'm14_source_sha256':hashlib.sha256(canon(m14)).hexdigest(),
            'm15_receipt':produce(convert_source(m14)),
            'claim':'M14_ONE_VARIABLE_POLYNOMIAL_INCLUSION_DECIDED_AS_M15_FORALL'}
