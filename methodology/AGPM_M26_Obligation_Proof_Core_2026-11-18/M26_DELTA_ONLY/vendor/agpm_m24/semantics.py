"""M24 exact, deliberately narrow, M22<->M23 source-language embedding.

No inference from M23 GLOBAL_INCLUDED to M22 FORALL is allowed.  The extra
M23 base axis is a nonempty closed dummy interval, and the M23 fiber is half
open.  This module is part of the explicitly declared trusted semantic core.
"""
from __future__ import annotations
from fractions import Fraction as F
from agpm_m20 import algebra as algebra20, source as source20
from agpm_m23 import poly as poly23

BRIDGE_KIND='M22_EXISTS_TO_M23_EMBEDDED_NONEMPTY_V1'


def typed_equal(a,b):
    if type(a)!=type(b):return False
    if type(a) is dict:return set(a)==set(b) and all(typed_equal(a[k],b[k]) for k in a)
    if type(a) is list:return len(a)==len(b) and all(typed_equal(x,y) for x,y in zip(a,b))
    return a==b


def canonical(obj):
    return poly23.encoded(obj)


def _sparse_2d(poly):
    return [[power,0,str(coef)] for power,coef in enumerate(poly) if coef!=0]


def embed(m22_source,grid_x=None):
    """Derive the single permitted embedding from M22 conjunction to M23.

    M22: exists x in [a,b], y in [c,d): AND_i P_i(x,y) <=/< 0
    M23: exists x in [a,b], t in [0,1], z in [c,d): same predicates;
         P_i(x,z)=a_i(x) z + b_i(x), no dependence on dummy t.
    For any nonempty dummy interval, existential nonemptiness is equivalent.
    """
    polys,dx,dy=source20.parse(m22_source)
    if m22_source['quantifier']!='EXISTS':raise ValueError('BRIDGE_REQUIRES_M22_EXISTS_NOT_FORALL')
    xlo,xhi,xlc,xuc=dx;zlo,zhi,zlc,zuc=dy
    if xlo is None or xhi is None or not xlo<xhi or not xlc or not xuc:
        raise ValueError('BRIDGE_REQUIRES_NONEMPTY_CLOSED_FINITE_X')
    if zlo is None or zhi is None or not zlo<zhi or not zlc or zuc:
        raise ValueError('BRIDGE_REQUIRES_NONEMPTY_LEFT_CLOSED_RIGHT_OPEN_Y')
    f=m22_source['formula']
    if type(f) is not dict:raise ValueError('BRIDGE_REQUIRES_CONJUNCTION')
    if list(f)==['atom'] and len(polys)==1 and type(f['atom']) is int and f['atom']==0: pass
    elif list(f)==['all'] and type(f['all']) is list and len(f['all'])==len(polys) and all(type(v) is dict and v=={'atom':i} for i,v in enumerate(f['all'])):pass
    else:raise ValueError('BRIDGE_REQUIRES_EXACT_ATOM_CONJUNCTION')
    z_atoms=[]
    for p,atom in zip(polys,m22_source['atoms']):
        op=atom['relation']
        if op not in ('<','<='):raise ValueError('BRIDGE_ONLY_LT_LE_ATOMS')
        if len(p)>2:raise ValueError('BRIDGE_REQUIRES_AFFINE_Y')
        b=p[0];a=p[1] if len(p)>1 else algebra20.ZERO
        z_atoms.append({'a':_sparse_2d(a),'b':_sparse_2d(b),'op':'lt' if op=='<' else 'le'})
    if len('BR_'+m22_source['source_id'])>65:raise ValueError('BRIDGE_ID_OVER_BUDGET')
    if grid_x is None:grid_x=[str(xlo),str(xhi)]
    if type(grid_x) is not list or not 2<=len(grid_x)<=5:raise ValueError('INVALID_BRIDGE_GRID')
    # Exactly those strings; the M23 source parser certifies endpoints and strict order.
    m23={'schema':poly23.SCHEMA,'source_id':'BR_'+m22_source['source_id'],
         'base_axes':[[str(xlo),str(xhi)],['0','1']],
         'grid_axes':[grid_x,['0','1']],
         'z_interval':[str(zlo),str(zhi)],'base_atoms':[], 'z_atoms':z_atoms}
    poly23.parse(m23)
    return m23


def check_embedding(m22_source,m23_source):
    """Exact source equality. Split grid changes only proof partition, not domain."""
    poly23.parse(m23_source)
    expected=embed(m22_source,m23_source['grid_axes'][0])
    if not typed_equal(expected,m23_source):
        raise ValueError('SOURCE_SEMANTIC_EMBEDDING_MISMATCH')
    return True
