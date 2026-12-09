"""Fail-closed M28 independent IR verifier; does not import M28 producer/emitter.

Reaudits original M26 export with byte-pinned M26 checker, then checks every
bridged fact against native source. SHA-256 is an integrity receipt, never a proof.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json,re
from agpm_m26 import independent_checker as m26

SCHEMA='agpm-m28-formal-ir-v1'
PARENT='ebf6050e23c66a68442abcf76f1f8298049f68d3'
LEVEL='PURE_PROPOSITIONAL_ENTAILMENT_NATIVE_LEAVES_OPEN'

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str

def serialize(x):
    return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')

def same(a,b):return serialize(a)==serialize(b)

def fingerprint(x):return hashlib.sha256(serialize(x)).hexdigest()

def exact(x,fields):
    if type(x) is not dict or set(x)!=set(fields):raise ValueError('WRONG_IR_KEY_SET')

def audit(ir,export):
    exact(ir,('schema','case_id','parent_commit','m26_export_sha256','m26_root',
        'm26_python_status','root_claim','root_assumption_ledger','bridge_level',
        'source_semantics','native_leaf_contracts','nodes','formal_kernel_status','ir_sha256'))
    if ir['schema']!=SCHEMA or ir['parent_commit']!=PARENT or ir['bridge_level']!=LEVEL:
        raise ValueError('IR_SCHEMA_PARENT_OR_SCOPE')
    if ir['source_semantics']!='OPAQUE_M25_LITERAL_ATOMS' or ir['formal_kernel_status']!='NOT_EXECUTED':
        raise ValueError('ILLEGAL_FORMAL_STATUS_PROMOTION')
    if type(ir['case_id']) is not str or not re.fullmatch('[A-Z][A-Z0-9_]{0,79}',ir['case_id']):
        raise ValueError('ILLEGAL_CASE_ID')
    x=dict(ir);digest=x.pop('ir_sha256')
    if type(digest) is not str or digest!=fingerprint(x):raise ValueError('IR_HASH_DRIFT')
    state=m26.audit_export(export)
    if ir['m26_export_sha256']!=export['export_sha256'] or ir['m26_root']!=export['root']:
        raise ValueError('PARENT_EXPORT_NOT_MATCHED')
    for k,j in (('m26_python_status','proof_status'),('root_claim','root_claim'),('root_assumption_ledger','assumption_ledger')):
        if not same(ir[k],export[j]):raise ValueError('ROOT_SOURCE_OR_CONDITIONAL_MISMATCH')
    if type(ir['nodes']) is not list or len(ir['nodes'])!=len(export['nodes']):raise ValueError('FORMAL_NODE_COUNT_MISMATCH')
    for idx,(r,orig) in enumerate(zip(ir['nodes'],export['nodes'])):
        exact(r,('id','rule','deps','params','claim'))
        if not same(r,{k:orig[k] for k in ('id','rule','deps','params','claim')}):
            raise ValueError(f'GRAPH_RULE_OR_DEPENDENCY_DRIFT_AT_{idx}')
    nleaves=[r for r in export['nodes'] if r['rule']=='M25_NATIVE']
    if type(ir['native_leaf_contracts']) is not list or len(ir['native_leaf_contracts'])!=len(nleaves):
        raise ValueError('NATIVE_LEAF_LEDGER_MISMATCH')
    for r,orig in zip(ir['native_leaf_contracts'],nleaves):
        exact(r,('node_id','formula','open_assumptions','payload_sha256'))
        target={'node_id':orig['id'],'formula':orig['claim']['formula'],
                'open_assumptions':orig['claim']['open_assumptions'],
                'payload_sha256':fingerprint(orig['payload'])}
        if not same(r,target):raise ValueError('NATIVE_LEAF_SOURCE_OR_CLAIM_CHANGED')
    if len(nleaves)<1:raise ValueError('NATIVE_MISSING')
    return len(ir['nodes']),len(nleaves),state['proof_status']

def verify(ir,export):
    try:
        nc,nn,status=audit(ir,export)
        return Verdict(True,f'PASS | nodes={nc} native={nn} python_status={status} kernel=NOT_EXECUTED')
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,AssertionError,RecursionError,
            OverflowError,ZeroDivisionError,AttributeError) as e:
        return Verdict(False,'REJECT | '+str(e))
