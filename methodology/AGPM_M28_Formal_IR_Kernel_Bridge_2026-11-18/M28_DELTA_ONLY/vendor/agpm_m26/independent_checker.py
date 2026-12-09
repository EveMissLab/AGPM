"""AGPM–M26 independent checker: graph obligations and replayable proof-core export.

Never imports M26 producer.  Every M25 leaf is fully replayed by the exact
byte-pinned M25 independent checker.  This is NOT a Lean/Coq kernel.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from copy import deepcopy
import re
from agpm_m25 import independent_checker as m25
from agpm_m24.semantics import typed_equal, canonical
from agpm_m25.semantics import literal as signed_literal

SCHEMA='agpm-m26-obligation-propagation-proof-core-v1'
METHOD='M25_NATIVE_SEQUENT_DAG_FIXED_PREMISE_REPLAYABLE_CORE'
PARENT='947a6fe66ddb2b4a89751c7fc35e725d54c89c47'
EXPORT_SCHEMA='agpm-m26-theorem-proof-core-export-v1'
GUARDS={
 'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
 'general_cad':False,'complete_multivariate_qe':False,'arbitrary_m25_extension':False,
 'global_shortest_proof':False,'semantic_minimum_assumptions':False,
 'hash_is_semantic_proof':False,'finite_sampling_is_proof':False,
 'conditional_promoted_to_closed':False
}
RULES={'M25_NATIVE','ASSUME_LITERAL','ALIAS','AND_INTRO','AND_ELIM',
       'IMPLIES_INTRO','MODUS_PONENS','CONCORDANCE'}
NODE_CAP=2048
DEP_CAP=8
NATIVE_CAP=48

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str
    status:str='REJECTED'


def exact(x,fields):
    if type(x) is not dict or set(x)!=set(fields):
        raise ValueError('EXACT_KEYS_REQUIRED:'+','.join(fields))


def same(x,y):return typed_equal(x,y)


def digest(data):return sha256(canonical(data)).hexdigest()


def formula(f,depth=0):
    if depth>20 or type(f) is not dict:raise ValueError('FORMULA_DEPTH_OR_SHAPE')
    k=f.get('tag')
    if k=='literal':
        exact(f,('tag','system','source_sha256','quantifier','value'))
        if not same(f,signed_literal(f['system'],f['source_sha256'],f['quantifier'],f['value'])):
            raise ValueError('FALSE_LITERAL_TYPE')
    elif k=='and':
        exact(f,('tag','parts'))
        if type(f['parts']) is not list or not 2<=len(f['parts'])<=DEP_CAP:
            raise ValueError('AND_FORMULA_SHAPE')
        for v in f['parts']:formula(v,depth+1)
    elif k=='implies':
        exact(f,('tag','antecedent','consequent'))
        formula(f['antecedent'],depth+1); formula(f['consequent'],depth+1)
    else:raise ValueError('FORMULA_CONNECTIVE_NOT_ALLOWED')


def claim(f,assumptions):return {'formula':f,'open_assumptions':sorted(assumptions)}


def bindings_of_m25(native,leaf_id):
    """Reconstruct scoped open assumptions from the *verified* M25 graph."""
    local=native['root_claim']['open_assumptions']
    found={}
    for n in native['nodes']:
        if n['rule']=='ASSUME_M15' and n['id'] in local:
            found[leaf_id+'::'+n['id']]=n['claim']['formula']
    if len(found)!=len(local):raise ValueError('M25_ASSUMPTION_BINDINGS_UNAVAILABLE')
    return found


def audit_nodes(nodes,root,strict_connected=False):
    if type(nodes) is not list or not 1<=len(nodes)<=NODE_CAP or type(root) is not str:
        raise ValueError('GRAPH_NODE_SIZE_OR_ROOT')
    states={};depmap={};all_bindings={};native_count=0;discharge_count=0
    for row in nodes:
        exact(row,('id','rule','deps','payload','params','claim'))
        nid,rule,deps=row['id'],row['rule'],row['deps']
        if type(nid) is not str or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}',nid) or nid in states:
            raise ValueError('NODE_DUPLICATE_OR_INVALID_ID')
        if type(rule) is not str or rule not in RULES:
            raise ValueError('NODE_RULE_UNRECOGNIZED')
        if (type(deps) is not list or len(deps)>DEP_CAP or any(type(d) is not str or d not in states for d in deps)
            or len(deps)!=len(set(deps))):
            raise ValueError('GRAPH_BAD_DEPENDENCIES_OR_CYCLE')
        prev=[states[d] for d in deps]
        prm=row['params']; data=row['payload']
        if rule=='M25_NATIVE':
            if deps or prm is not None or type(data) is not dict:raise ValueError('NATIVE_NODE_SHAPE')
            v=m25.verify(data)
            if not v.accepted:raise ValueError('UNVERIFIED_M25_NATIVE:'+v.detail)
            f=data['root_claim']['formula']
            inherited=bindings_of_m25(data,nid)
            for a,b in inherited.items():
                if a in all_bindings:raise ValueError('COLLIDING_M25_HYPOTHESIS')
                all_bindings[a]=b
            ctx=set(inherited);native_count+=1
        elif rule=='ASSUME_LITERAL':
            if deps or prm is not None or type(data) is not dict:
                raise ValueError('ASSUMPTION_NODE_SHAPE')
            formula(data)
            if data['tag']!='literal':raise ValueError('ONLY_LITERAL_OPEN_ASSUMPTION')
            f=data;ctx={nid}
            all_bindings[nid]=data
        else:
            if data is not None:raise ValueError('DERIVED_NODE_MUST_HAVE_NO_PAYLOAD')
            if rule=='ALIAS':
                if len(prev)!=1 or prm is not None:raise ValueError('ALIAS_SHAPE')
                f=prev[0]['formula'];ctx=set(prev[0]['open_assumptions'])
            elif rule=='AND_INTRO':
                if not 2<=len(prev)<=DEP_CAP or prm is not None:raise ValueError('AND_INTRO_SHAPE')
                f={'tag':'and','parts':[q['formula'] for q in prev]}
                ctx=set().union(*(set(q['open_assumptions']) for q in prev))
            elif rule=='AND_ELIM':
                if len(prev)!=1:raise ValueError('AND_ELIM_SHAPE')
                exact(prm,('index',))
                idx=prm['index'];p=prev[0]['formula']
                if p.get('tag')!='and' or type(idx) is not int or not 0<=idx<len(p['parts']):
                    raise ValueError('AND_ELIM_WRONG_INDEX_OR_PREMISE')
                f=p['parts'][idx];ctx=set(prev[0]['open_assumptions'])
            elif rule=='IMPLIES_INTRO':
                if len(prev)!=1:raise ValueError('IMPLIES_INTRO_SHAPE')
                exact(prm,('assumption_id',))
                a=prm['assumption_id']; ctx=set(prev[0]['open_assumptions'])
                if type(a) is not str or a not in ctx or a not in all_bindings:
                    raise ValueError('UNJUSTIFIED_HYPOTHESIS_DISCHARGE')
                f={'tag':'implies','antecedent':all_bindings[a],'consequent':prev[0]['formula']}
                ctx.remove(a);discharge_count+=1
            elif rule=='MODUS_PONENS':
                if len(prev)!=2 or prm is not None:raise ValueError('MP_SHAPE')
                p=prev[0]['formula']
                if p.get('tag')!='implies' or not same(p['antecedent'],prev[1]['formula']):
                    raise ValueError('MODUS_PONENS_NOT_JUSTIFIED')
                f=p['consequent'];ctx=set(prev[0]['open_assumptions'])|set(prev[1]['open_assumptions'])
            elif rule=='CONCORDANCE':
                if len(prev)!=2 or prm is not None:raise ValueError('CONCORDANCE_SHAPE')
                if not same(prev[0]['formula'],prev[1]['formula']):raise ValueError('CONCORDANCE_FALSE_FORMULA')
                f=prev[0]['formula'];ctx=set(prev[0]['open_assumptions'])|set(prev[1]['open_assumptions'])
            else:raise ValueError('MISSING_RULE_INTERPRETATION')
        formula(f)
        asserted=claim(f,ctx)
        if not same(row['claim'],asserted):raise ValueError('FALSIFIED_NODE_CLAIM:'+nid)
        states[nid]=asserted;depmap[nid]=deps
    if root not in states:raise ValueError('GRAPH_ROOT_MISSING')
    required={root};pending=[root]
    while pending:
        x=pending.pop()
        for dep in depmap[x]:
            if dep not in required:required.add(dep);pending.append(dep)
    if strict_connected and len(required)!=len(nodes):raise ValueError('COMPACT_CORE_IS_NOT_MINIMAL_DEP_CLOSURE')
    ctx=states[root]['open_assumptions']
    ledger=[{'id':i,'formula':all_bindings[i]} for i in ctx]
    for entry in ledger:formula(entry['formula'])
    return {'root_claim':states[root],
            'proof_status':'CONDITIONAL' if ctx else 'CLOSED',
            'required_ids':required,'assumption_ledger':ledger,
            'native_leaves':native_count,'discharges':discharge_count,
            'count':len(nodes)}


def audit_export(export):
    exact(export,('schema','method','parent_commit','parent_graph_sha256','nodes','root',
                  'root_claim','proof_status','assumption_ledger','minimality','scope_guards','export_sha256'))
    if export['schema']!=EXPORT_SCHEMA or export['method']!=METHOD or export['parent_commit']!=PARENT:
        raise ValueError('EXPORT_SCHEMA_OR_PARENT_CHANGED')
    if export['minimality']!='EXACT_FIXED_DEPENDENCY_ANCESTOR_CLOSURE' or not same(export['scope_guards'],GUARDS):
        raise ValueError('EXPORT_SCOPE_OR_MINIMALITY_PROMOTION')
    if type(export['parent_graph_sha256']) is not str or not re.fullmatch('[0-9a-f]{64}',export['parent_graph_sha256']):
        raise ValueError('INVALID_PARENT_GRAPH_FINGERPRINT')
    raw={k:v for k,v in export.items() if k!='export_sha256'}
    if export['export_sha256']!=digest(raw):raise ValueError('EXPORT_CONTENT_SHA_CHANGED')
    state=audit_nodes(export['nodes'],export['root'],True)
    if not same(state['root_claim'],export['root_claim']) or state['proof_status']!=export['proof_status'] or not same(state['assumption_ledger'],export['assumption_ledger']):
        raise ValueError('EXPORT_THEOREM_CLAIM_OR_CONTEXT_FALSE')
    if state['native_leaves']<1:raise ValueError('EXPORT_MISSING_VERIFIED_NATIVE')
    return state


def audit(doc):
    exact(doc,('schema','method','parent_commit','graph_id','nodes','root',
               'root_claim','proof_status','assumption_ledger','export','graph_sha256','scope_guards'))
    if doc['schema']!=SCHEMA or doc['method']!=METHOD or doc['parent_commit']!=PARENT or not same(doc['scope_guards'],GUARDS):
        raise ValueError('M26_SCHEMA_PARENT_OR_SCOPE_CHANGED')
    if type(doc['graph_id']) is not str or not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,63}',doc['graph_id']):
        raise ValueError('GRAPH_ID_SHAPE')
    base={k:doc[k] for k in ('schema','method','parent_commit','graph_id','nodes','root','scope_guards')}
    if doc['graph_sha256']!=digest(base):raise ValueError('OUTER_GRAPH_SHA_MISMATCH')
    state=audit_nodes(doc['nodes'],doc['root'])
    if state['native_leaves']<1 or state['native_leaves']>NATIVE_CAP:
        raise ValueError('NATIVE_LEAF_BUDGET_OR_MISSING')
    if not same(doc['root_claim'],state['root_claim']) or doc['proof_status']!=state['proof_status'] or not same(doc['assumption_ledger'],state['assumption_ledger']):
        raise ValueError('THEOREM_ROOT_OR_OPEN_OBLIGATIONS_FALSE')
    expo=doc['export']; expstate=audit_export(expo)
    keep=[row for row in doc['nodes'] if row['id'] in state['required_ids']]
    if not same(expo['nodes'],keep) or expo['root']!=doc['root'] or expo['parent_graph_sha256']!=doc['graph_sha256']:
        raise ValueError('EXTRACTED_PROOF_CORE_NOT_EXACT')
    if not same(expstate['root_claim'],state['root_claim']) or expstate['proof_status']!=state['proof_status'] or not same(expstate['assumption_ledger'],state['assumption_ledger']):
        raise ValueError('EXTRACTED_PROOF_CHANGED_THEOREM')
    return state,expstate


def verify(rec):
    try:
        state,exp=audit(rec)
        return Verdict(True,'PASS | status='+state['proof_status']+' | full='+str(state['count'])+
                       ' core='+str(exp['count'])+' | assumptions='+str(len(state['assumption_ledger']))+
                       ' | m25_native='+str(state['native_leaves'])+' | export_replayed=true',state['proof_status'])
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,AssertionError,RecursionError,
            AttributeError,OverflowError,ZeroDivisionError) as e:
        return Verdict(False,'REJECT | '+type(e).__name__+': '+str(e))
