"""M20 strict typed source parser and bounded semialgebraic formula semantics."""
from __future__ import annotations
from . import algebra as a
from fractions import Fraction as Q
SCHEMA='agpm-m20-higher-fiber-source-v1'
RELS=('=','!=','<','<=','>','>=')

class Unresolved(Exception):pass

def strict(obj,keys):
    if type(obj) is not dict or set(obj)!=set(keys):raise ValueError('source keys/shape')

def interval(obj):
    strict(obj,('lower','upper','lower_closed','upper_closed'))
    l=a.rat(obj['lower']) if obj['lower'] is not None else None
    u=a.rat(obj['upper']) if obj['upper'] is not None else None
    if type(obj['lower_closed']) is not bool or type(obj['upper_closed']) is not bool:raise ValueError('closed flag type')
    if (l is None and obj['lower_closed']) or (u is None and obj['upper_closed']):raise ValueError('infinite endpoint closed')
    if l is not None and u is not None and (l>u or l==u and not (obj['lower_closed'] and obj['upper_closed'])):
        raise ValueError('empty interval unsupported')
    return (l,u,obj['lower_closed'],obj['upper_closed'])

def validate_formula(f,n,depth=0):
    if depth>14:raise ValueError('formula depth')
    if type(f) is not dict or len(f)!=1:raise ValueError('formula shape')
    k,v=next(iter(f.items()))
    if k=='atom':
        if type(v) is not int or not 0<=v<n:raise ValueError('atom index')
    elif k=='not':validate_formula(v,n,depth+1)
    elif k in ('all','any'):
        if type(v) is not list or not 1<=len(v)<=12:raise ValueError('invalid compound list')
        for child in v:validate_formula(child,n,depth+1)
    else:raise ValueError('unknown formula node')

def parse(s):
    strict(s,('schema','source_id','variables','atoms','formula','quantifier','domain'))
    if s['schema']!=SCHEMA or s['variables']!=['x','y']:raise ValueError('source schema/variables')
    id_=s['source_id']
    if type(id_) is not str or not 1<=len(id_)<=90 or not id_.isascii() or not id_.replace('_','').isalnum():raise ValueError('source id')
    if s['quantifier'] not in ('EXISTS','FORALL') or type(s['quantifier']) is not str:raise ValueError('quantifier')
    atoms=s['atoms']
    if type(atoms) is not list or not 1<=len(atoms)<=3:raise ValueError('atoms count')
    polys=[]
    for v in atoms:
        strict(v,('coeffs','relation'))
        if type(v['relation']) is not str or v['relation'] not in RELS:raise ValueError('invalid relation')
        poly=a.normalize_bivar(v['coeffs'])
        polys.append(poly)
    validate_formula(s['formula'],len(polys))
    strict(s['domain'],('x','y'))
    return polys,interval(s['domain']['x']),interval(s['domain']['y'])

def formula_value(f,atom_truth):
    k,v=next(iter(f.items()))
    if k=='atom':return atom_truth[v]
    if k=='not':return not formula_value(v,atom_truth)
    if k=='all':return all(formula_value(ch,atom_truth) for ch in v)
    if k=='any':return any(formula_value(ch,atom_truth) for ch in v)
    raise ValueError('bad formula')

def relation(sign,op):
    if op=='=':return sign==0
    if op=='!=':return sign!=0
    if op=='<':return sign<0
    if op=='<=':return sign<=0
    if op=='>':return sign>0
    if op=='>=':return sign>=0
    raise ValueError('invalid rel')

def contains(q,iv):
    l,u,lc,uc=iv
    return (l is None or (q>=l if lc else q>l)) and (u is None or (q<=u if uc else q<u))

def signs_truth(src,signs):
    truth=[relation(s,atom['relation']) for s,atom in zip(signs,src['atoms'])]
    return bool(formula_value(src['formula'],truth))
