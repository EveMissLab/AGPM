"""Independent M15 compatibility checker: never calls M16/M15 producers.

The original M15 checker must be imported from byte-pinned Git worktree.
A successful result compares SAME ORIGINAL SOURCE SEMANTICS only for sources
independent of y over a known nonempty y-domain.
"""
from __future__ import annotations
import json
from . import independent_checker as m16


def check(records,original_m15_checker):
    if type(records) is not dict or set(records)!={'schema','records'} or records['schema']!='agpm-m16-m15-reduction-v1':
        raise ValueError('BRIDGE_SCHEMA')
    rows=records['records']
    if type(rows) is not list or not 1<=len(rows)<=20:raise ValueError('BRIDGE_ROWS')
    for row in rows:
        if type(row) is not dict or set(row)!={'source_id','m16_receipt','m15_receipt'}:raise ValueError('BRIDGE_ROW_SCHEMA')
        a=row['m16_receipt'];b=row['m15_receipt'];source=a['source']
        if not m16.verify(a).accepted:raise ValueError('M16_CHECK_FAILED')
        if not original_m15_checker.verify(b).accepted:raise ValueError('M15_CHECK_FAILED')
        if type(row['source_id']) is not str or row['source_id']!=source['source_id']:
            raise ValueError('BRIDGE_ID')
        # Complete re-derivation of one-dimensional reduction. No adapter import.
        atoms,all_eq,dx,dy=m16.source_parts(source)
        if any(bool(yco) for yco,xco in atoms):raise ValueError('NOT_Y_INDEPENDENT')
        expected={'schema':'agpm-m15-univariate-source-v1','source_id':source['source_id'],
                  'variable':'x','domain':source['domain']['x'],
                  'atoms':[{'coeffs':atom['b'],'relation':atom['relation']} for atom in source['atoms']],
                  'formula':source['formula'],'quantifier':source['quantifier']}
        if not m16.typed_equal(b['source'],expected):raise ValueError('TRANSLATION_CHANGED')
        if b['result']['truth'] is not a['result']['truth']:
            raise ValueError('CROSS_MODEL_SEMANTICS_DISAGREE')
    return len(rows)
