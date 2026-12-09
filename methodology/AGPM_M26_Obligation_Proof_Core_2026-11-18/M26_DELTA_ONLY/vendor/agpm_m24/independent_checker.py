"""M24 fail-closed independent proof-DAG auditor.

NEVER imports agpm_m24.producer. Existing native receipt checkers are
byte-pinned under vendor. M24 source embedding and DAG rule code are an
explicit new trusted kernel, not a Lean/Coq formal verification.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
import re
from agpm_m22 import independent_checker as c22
from agpm_m23 import independent_checker as c23
from agpm_m23 import poly as p23
from .semantics import embed,check_embedding,typed_equal,canonical

SCHEMA='agpm-m24-cross-domain-proof-graph-v1'
METHOD='NATIVE_M22_M23_SEMANTIC_EMBEDDING_TYPED_ACYCLIC_DAG'
PARENT='8154257dc567b3ca9f8195c2afa4c8a699ec0416'
GUARDS={'general_cad':False,'complete_multivariate_qe':False,
        'arbitrary_domain_embedding':False,'unbounded_cover':False,
        'forall_exists_interchange':False,'m13_m21_unified':False,
        'lean_coq_checked':False,'rh_proved':False,'grh_proved':False,
        'bsd_proved':False,'sampled_points_are_proof':False}
KINDS={'M23_GLOBAL_INCLUDED':'M23_ALL_BASE_EXISTS','M23_GLOBAL_DISJOINT':'M23_ALL_BASE_EXISTS',
       'M23_UNIFORM_WITNESS':'M23_ALL_BASE_EXISTS','M23_SOURCE_WITNESS':'M23_NONEMPTY',
       'M23_PROJECT':'M23_POINTWISE_EQUIVALENCE'}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str


def exact(o,keys):
    if type(o) is not dict or set(o)!=set(keys):
        raise ValueError('EXACT_KEYS_VIOLATION')


def native22(rec):
    if not c22.verify(rec).accepted:raise ValueError('UNTRUSTED_M22_NATIVE_RECEIPT')
    result=rec['result']
    if result['quantifier'] not in ('EXISTS','FORALL') or type(result['truth']) is not bool:
        raise ValueError('M22_NATIVE_QUANTIFIER_OR_BOOLEAN')
    return {'kind':'M22_'+result['quantifier'],'source_sha256':rec['source_sha256'],'value':result['truth']}


def native23(rec):
    if not c23.verify(rec).accepted:raise ValueError('UNTRUSTED_M23_NATIVE_RECEIPT')
    mode=rec['mode']
    if mode in ('GLOBAL_INCLUDED','GLOBAL_DISJOINT','UNIFORM_WITNESS'):
        kind='M23_ALL_BASE_EXISTS'; value=(mode!='GLOBAL_DISJOINT')
    elif mode=='SOURCE_WITNESS': kind='M23_NONEMPTY'; value=True
    elif mode=='PROJECT': kind='M23_POINTWISE_EQUIVALENCE'; value=None
    else:raise ValueError('UNSUPPORTED_M23_MODE')
    return {'kind':kind,'source_sha256':rec['source_sha256'],'value':value}


def audit(rec):
    exact(rec,('schema','method','parent_commit','graph_id','nodes','root','root_claim','graph_sha256','scope_guards'))
    if rec['schema']!=SCHEMA or rec['method']!=METHOD or rec['parent_commit']!=PARENT or not typed_equal(rec['scope_guards'],GUARDS):
        raise ValueError('GRAPH_SCHEMA_OR_SCOPE_PROMOTION')
    if type(rec['graph_id']) is not str or not re.fullmatch('[A-Za-z0-9_]{1,64}',rec['graph_id']):
        raise ValueError('BAD_GRAPH_ID')
    fingerprint=dict(rec);fingerprint.pop('graph_sha256')
    if type(rec['graph_sha256']) is not str or sha256(canonical(fingerprint)).hexdigest()!=rec['graph_sha256']:
        raise ValueError('GRAPH_FINGERPRINT_CHANGED')
    nodes=rec['nodes'];root=rec['root']
    if type(nodes) is not list or not 3<=len(nodes)<=32:
        raise ValueError('GRAPH_SIZE_BOUNDS')
    if type(root) is not str:raise ValueError('BAD_ROOT')
    seen={}; refs={};depsmap={}; count22=count23=0
    for node in nodes:
        exact(node,('id','rule','deps','receipt','params','claim'))
        nid=node['id'];rule=node['rule']; deps=node['deps']
        if type(nid) is not str or not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,63}',nid) or nid in seen:
            raise ValueError('DUPLICATE_OR_INVALID_NODE_ID')
        if type(rule) is not str or type(deps) is not list or not all(type(d) is str for d in deps) or len(set(deps))!=len(deps):
            raise ValueError('INVALID_NODE_RULE_OR_EDGES')
        if any(d not in seen for d in deps):raise ValueError('FORWARD_EDGE_CYCLE_OR_MISSING_PREMISE')
        if rule in ('M22_NATIVE','M23_NATIVE'):
            if deps or node['params'] is not None or type(node['receipt']) is not dict:
                raise ValueError('UNTRUSTED_NATIVE_NODE_SHAPE')
            claim=native22(node['receipt']) if rule=='M22_NATIVE' else native23(node['receipt'])
            count22+=(rule=='M22_NATIVE');count23+=(rule=='M23_NATIVE')
        elif rule in ('M23_TO_M22_EXISTS','M22_TO_M23_NONEMPTY'):
            if len(deps)!=2 or node['receipt'] is not None or node['params'] is not None:
                raise ValueError('BRIDGE_NODE_SHAPE')
            m22,m23=deps
            if refs[m22]['rule']!='M22_NATIVE' or refs[m23]['rule']!='M23_NATIVE':
                raise ValueError('BRIDGE_REQUIRES_VERIFIED_NATIVE_LEAVES_IN_ORDER')
            r22=refs[m22]['receipt'];r23=refs[m23]['receipt']; src22=r22['source'];src23=r23['source']
            check_embedding(src22,src23)
            if seen[m22]['kind']!='M22_EXISTS':raise ValueError('FORALL_NOT_EXISTENTIAL_BRIDGE')
            if rule=='M23_TO_M22_EXISTS':
                if seen[m23]['kind']=='M23_ALL_BASE_EXISTS': value=seen[m23]['value']
                elif seen[m23]['kind']=='M23_NONEMPTY' and seen[m23]['value'] is True:value=True
                else:raise ValueError('M23_PROJECT_HAS_NO_GLOBAL_TRUTH')
                claim={'kind':'M22_EXISTS','source_sha256':seen[m22]['source_sha256'],'value':value}
            else:
                claim={'kind':'M23_NONEMPTY','source_sha256':seen[m23]['source_sha256'],'value':seen[m22]['value']}
        elif rule=='EXISTENTIAL_CONCORDANCE':
            if len(deps)!=4 or node['receipt'] is not None or node['params'] is not None:
                raise ValueError('CONCORDANCE_NODE_SHAPE')
            a,b,c,d=deps
            if [refs[z]['rule'] for z in deps]!=['M22_NATIVE','M23_NATIVE','M23_TO_M22_EXISTS','M22_TO_M23_NONEMPTY']:
                raise ValueError('CONCORDANCE_TYPE_ERROR')
            if refs[c]['deps']!=[a,b] or refs[d]['deps']!=[a,b]:
                raise ValueError('CONCORDANCE_UNLINKED_BRIDGES')
            if not typed_equal(seen[a],seen[c]) or not typed_equal(seen[d],{'kind':'M23_NONEMPTY','source_sha256':seen[b]['source_sha256'],'value':seen[a]['value']}):
                raise ValueError('CROSS_DOMAIN_VERDICTS_DISAGREE')
            claim={'kind':'M24_CROSS_VERIFIED_EXISTENTIAL','m22_source_sha256':seen[a]['source_sha256'],
                   'm23_source_sha256':seen[b]['source_sha256'],'value':seen[a]['value'],'concordant':True}
        elif rule=='CONJUNCT_INDEPENDENT':
            if not 2<=len(deps)<=8 or node['receipt'] is not None or node['params'] is not None:
                raise ValueError('CONJUNCTION_SHAPE')
            if any(seen[d]['kind']!='M24_CROSS_VERIFIED_EXISTENTIAL' for d in deps):
                raise ValueError('CONJUNCTION_MUST_USE_COMPLETE_CROSS_VERIFICATION')
            hashes=[seen[d]['m22_source_sha256'] for d in deps]
            if hashes!=sorted(set(hashes)):
                raise ValueError('CONJUNCTION_DUPLICATE_OR_ORDER')
            claim={'kind':'M24_INDEPENDENT_CONJUNCTION','sources':hashes,
                   'all_exist':all(seen[d]['value'] is True for d in deps),
                   'all_verified':True}
        else:raise ValueError('UNREGISTERED_INFERENCE_RULE')
        if not typed_equal(node['claim'],claim):raise ValueError('FALSIFIED_NODE_CLAIM:'+nid)
        seen[nid]=claim;refs[nid]=node;depsmap[nid]=deps
    if root not in seen or refs[root]['rule'] not in ('EXISTENTIAL_CONCORDANCE','CONJUNCT_INDEPENDENT'):
        raise ValueError('ROOT_NOT_CLOSED_CROSS_DOMAIN_PROOF')
    if count22<1 or count23<1:raise ValueError('MISSING_NATIVE_CHECKER')
    visited=set()
    def reach(id_):
        if id_ in visited:return
        visited.add(id_)
        for z in depsmap[id_]:reach(z)
    reach(root)
    if len(visited)!=len(nodes):raise ValueError('ORPHAN_NODES_NOT_ALLOWED')
    if not typed_equal(rec['root_claim'],seen[root]):raise ValueError('FALSE_ROOT_CLAIM')
    return seen[root],count22,count23,len(nodes)


def verify(rec):
    try:
        claim,n22,n23,n=audit(rec)
        return Verdict(True,f'ACCEPTED | closed_nodes={n} m22_native={n22} m23_native={n23} root={claim["kind"]}')
    except (TypeError,ValueError,KeyError,ArithmeticError,OverflowError,ZeroDivisionError,
            IndexError,AssertionError,RecursionError,AttributeError) as exc:
        return Verdict(False,'REJECTED | '+str(exc))
