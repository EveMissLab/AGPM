"""Untrusted adapter: only y-independent M16 sources to original M15 schema."""
from __future__ import annotations
from . import independent_checker as base

def translate(source):
    atoms,extras,dx,dy=base.source_parts(source)
    if len(atoms)>4 or any(aa for aa,bb in atoms):
        raise ValueError('M15_REDUCTION_REQUIRES_Y_INDEPENDENT_ATOMS')
    if sum(max(0,len(atom['b'])-1) for atom in source['atoms'])>16:
        raise ValueError('M15_DEGREE_BUDGET')
    return {'schema':'agpm-m15-univariate-source-v1',
            'source_id':source['source_id'],'variable':'x',
            'domain':source['domain']['x'],
            'atoms':[{'coeffs':atom['b'],'relation':atom['relation']} for atom in source['atoms']],
            'formula':source['formula'],'quantifier':source['quantifier']}
