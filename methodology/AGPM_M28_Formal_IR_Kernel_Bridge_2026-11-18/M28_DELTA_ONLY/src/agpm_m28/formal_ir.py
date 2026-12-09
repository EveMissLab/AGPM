"""Untrusted conversion from a *verified* M26 exported proof core to M28 Formal IR.

M25-native leaves remain explicit external hypotheses. Never call them kernel-proved.
"""
from __future__ import annotations
import hashlib
import json
import re
from agpm_m26 import independent_checker as m26

SCHEMA='agpm-m28-formal-ir-v1'
M27_PARENT='ebf6050e23c66a68442abcf76f1f8298049f68d3'
LEVEL='PURE_PROPOSITIONAL_ENTAILMENT_NATIVE_LEAVES_OPEN'

def canonical(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')

def hashobj(x):return hashlib.sha256(canonical(x)).hexdigest()

def _node_view(n):
    return {k:n[k] for k in ('id','rule','deps','params','claim')}

def transform(case_id,export):
    if not isinstance(case_id,str) or not re.fullmatch('[A-Z][A-Z0-9_]{0,79}',case_id):
        raise ValueError('BAD_FORMAL_CASE_ID')
    m26.audit_export(export)
    leaves=[{'node_id':n['id'],
             'formula':n['claim']['formula'],
             'open_assumptions':n['claim']['open_assumptions'],
             'payload_sha256':hashobj(n['payload'])}
            for n in export['nodes'] if n['rule']=='M25_NATIVE']
    if not leaves:raise ValueError('NO_M25_NATIVE_LEAVES')
    x={
        'schema':SCHEMA,'case_id':case_id,'parent_commit':M27_PARENT,
        'm26_export_sha256':export['export_sha256'],
        'm26_root':export['root'],'m26_python_status':export['proof_status'],
        'root_claim':export['root_claim'],'root_assumption_ledger':export['assumption_ledger'],
        'bridge_level':LEVEL,'source_semantics':'OPAQUE_M25_LITERAL_ATOMS',
        'native_leaf_contracts':leaves,
        'nodes':[_node_view(n) for n in export['nodes']],
        'formal_kernel_status':'NOT_EXECUTED'
    }
    x['ir_sha256']=hashobj(x)
    return x
