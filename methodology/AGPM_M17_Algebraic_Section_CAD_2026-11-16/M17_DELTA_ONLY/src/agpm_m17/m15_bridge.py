"""Untrusted M17-to-M15 *projection-root-count* bridge producer.

Does not claim M15 proves the two-variable CAD; M15 only checks the
univariate global projection polynomial's real-root exhaustiveness.
"""
from __future__ import annotations
from . import _m15_producer_ref as m15

def source_for_m15(m17):
    source=m17['source'];p=m17['proof']['global_squarefree']
    if len(p)>7:raise ValueError('M15_SOURCE_DEGREE_LIMIT')
    if any(len(t)>100 for t in p):raise ValueError('M15_SOURCE_INPUT_TOO_LONG')
    return {'schema':'agpm-m15-univariate-source-v1',
        'source_id':'M17_'+source['source_id'][:58],
        'variable':'x',
        'domain':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
        'atoms':[{'coeffs':p,'relation':'='}],
        'formula':{'atom':0},'quantifier':'EXISTS'}

def produce_bridge(m17):
    source=source_for_m15(m17)
    return {'schema':'agpm-m17-to-m15-projection-root-bridge-v1',
            'm17_source_sha256':m17['source_sha256'],
            'm17_global_squarefree':m17['proof']['global_squarefree'],
            'm17_critical_root_count':len(m17['proof']['x_root_intervals']),
            'm15_receipt':m15.produce(source),
            'claimed_proved_global_cad':False}
