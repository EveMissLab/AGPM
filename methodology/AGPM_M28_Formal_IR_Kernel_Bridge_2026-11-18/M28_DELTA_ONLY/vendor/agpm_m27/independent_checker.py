"""Independent M27 incremental graph recertification checker.

Critical trust rule: an M26 *before* graph must be fully checked within THIS
invocation. A current M26 *after* graph can reuse a node only when the row is
strictly identical, no predecessor is invalidated, and the pinned verifier
implementation is byte-identical. Changed nodes are independently evaluated.

Does NOT import agpm_m27.producer; does not trust a claimed hash, cache, or
source equivalence as mathematical evidence. Old M25 native leaves are checked
by the immutable M26 checker. No ambient persistent cache is trusted.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from itertools import chain
import json,re
from agpm_m26 import independent_checker as old
from agpm_m25 import independent_checker as m25
from agpm_m24.semantics import canonical, typed_equal

SCHEMA='agpm-m27-incremental-proof-recertification-v1'
METHOD='TRUST_PINNED_BASELINE_TYPED_TOPOLOGICAL_DIRTY_REPLAY_V1'
PARENT='dd59a03e62b0abeef12d71e389a4c4b92a2e69c4'
TRUST_EPOCH='152dd9e5c27a15eff71955c731ec6c438cf6e653a0acca5042161e4a5eeec07c'
GUARDS={
 'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
 'general_cad':False,'complete_multivariate_qe':False,'global_shortest_proof':False,
 'persistent_cache_without_replay':False,'hash_only_semantic_reuse':False,
 'unverified_changed_node_reuse':False,'arbitrary_kernel_migration':False,
 'all_graph_rewrites_supported':False,'sampling_is_proof':False,
 'global_incremental_optimality':False
}
RECORD_FIELDS=('schema','method','parent_commit','trust_epoch','before','after',
               'diff','reuse_ledger','result','scope_guards','receipt_sha256')
M26_FIELDS=('schema','method','parent_commit','graph_id','nodes','root',
            'root_claim','proof_status','assumption_ledger','export','graph_sha256','scope_guards')

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str
    status:str='REJECTED'


def exact(x,keys):
    if type(x) is not dict or set(x)!=set(keys):
        raise ValueError('EXACT_KEYS_REQUIRED:'+','.join(keys))


def same(x,y):return typed_equal(x,y)


def sha(data):return sha256(canonical(data)).hexdigest()


def trusted_epoch():
    """Bind running old checker/vendor bytes to frozen M26 ancestor manifest.

    NOTE: this guards accidental/drifted vendor substitutions under an otherwise
    intact M27 checker; full release hashes and Git parent checks remain required.
    """
    parent=Path(__file__).resolve().parents[2]
    pin=json.loads((parent/'references/M26_PARENT_SHA256_PIN.json').read_text('utf-8'))
    exact(pin,('schema','parent_commit','files'))
    if pin['schema']!='agpm-m27-m26-byte-pin-v1' or pin['parent_commit']!=PARENT:
        raise ValueError('TRUST_PIN_METADATA_CHANGED')
    entries=pin['files']
    if type(entries) is not list or len(entries)!=39:raise ValueError('TRUST_PIN_INVENTORY')
    labels=[];seen=set()
    for entry in entries:
        exact(entry,('parent_path','vendor_path','bytes','sha256'))
        path=entry['vendor_path']
        if type(path) is not str or not re.fullmatch(r'vendor/agpm_m(?:13|15|20|21|22|23|24|25|26)/[A-Za-z0-9_]+\.py',path):
            raise ValueError('INVALID_VENDOR_PATH')
        if path in seen:raise ValueError('DUPLICATE_VENDOR_PATH')
        seen.add(path)
        data=(parent/path).read_bytes()
        if len(data)!=entry['bytes'] or sha256(data).hexdigest()!=entry['sha256']:
            raise ValueError('TRUSTED_VENDOR_BYTES_CHANGED:'+path)
        labels.append(path+'='+entry['sha256'])
    digest=sha256('\n'.join(labels).encode('utf8')).hexdigest()
    if digest!=TRUST_EPOCH:raise ValueError('TRUST_EPOCH_MISMATCH')
    return digest


def _old_graph_proof(before):
    v=old.verify(before)
    if not v.accepted:raise ValueError('BASELINE_M26_REJECTED:'+v.detail)
    # Baseline self-contained theorem core is additionally audited by old.verify.
    return before


def _validate_new_envelope(after,before):
    exact(after,M26_FIELDS)
    if (after['schema']!=old.SCHEMA or after['method']!=old.METHOD
        or after['parent_commit']!=old.PARENT or not same(after['scope_guards'],old.GUARDS)):
        raise ValueError('M26_SEMANTIC_CONTRACT_CHANGED')
    if after['graph_id']!=before['graph_id'] or type(after['graph_id']) is not str:
        raise ValueError('GRAPH_IDENTITY_NOT_PRESERVED')
    base={k:after[k] for k in ('schema','method','parent_commit','graph_id','nodes','root','scope_guards')}
    if type(after['graph_sha256']) is not str or after['graph_sha256']!=old.digest(base):
        raise ValueError('NEW_GRAPH_SHA_MISMATCH')
    if type(after['nodes']) is not list or not 1<=len(after['nodes'])<=old.NODE_CAP:
        raise ValueError('NEW_GRAPH_SIZE_BUDGET')
    if type(after['root']) is not str:raise ValueError('NEW_ROOT_SHAPE')


def _rule_eval(row,states,bindings):
    """Independently reconstruct the exact M26 sequent rule for ONE dirty node.

    All dependencies are already verified in the current version. This routine
    deliberately does not invoke M26.audit_nodes on the new graph: it provides
    an independent incremental re-evaluation of the M26 inference rules.
    """
    nid,rule,deps=row['id'],row['rule'],row['deps']
    prev=[states[d] for d in deps]
    prm=row['params'];data=row['payload']
    if rule=='M25_NATIVE':
        if deps or prm is not None or type(data) is not dict:raise ValueError('M25_NATIVE_SHAPE')
        v=m25.verify(data)
        if not v.accepted:raise ValueError('CHANGED_NATIVE_NOT_CERTIFIED:'+v.detail)
        f=data['root_claim']['formula']
        local=old.bindings_of_m25(data,nid)
        if not all(k in bindings and same(bindings[k],v) for k,v in local.items()):
            raise ValueError('M25_HYPOTHESIS_BINDING_INVALID')
        ctx=set(local)
    elif rule=='ASSUME_LITERAL':
        if deps or prm is not None or type(data) is not dict:raise ValueError('ASSUMPTION_SHAPE')
        old.formula(data)
        if data['tag']!='literal' or nid not in bindings or not same(bindings[nid],data):
            raise ValueError('FALSE_ASSUMPTION_BINDING')
        f=data;ctx={nid}
    else:
        if data is not None:raise ValueError('DERIVED_PAYLOAD_PRESENT')
        if rule=='ALIAS':
            if len(prev)!=1 or prm is not None:raise ValueError('ALIAS_SHAPE')
            f=prev[0]['formula'];ctx=set(prev[0]['open_assumptions'])
        elif rule=='AND_INTRO':
            if not 2<=len(prev)<=old.DEP_CAP or prm is not None:raise ValueError('AND_INTRO_SHAPE')
            f={'tag':'and','parts':[p['formula'] for p in prev]}
            ctx=set(chain.from_iterable(p['open_assumptions'] for p in prev))
        elif rule=='AND_ELIM':
            if len(prev)!=1:raise ValueError('AND_ELIM_SHAPE')
            exact(prm,('index',));k=prm['index'];f0=prev[0]['formula']
            if f0['tag']!='and' or type(k) is not int or not 0<=k<len(f0['parts']):
                raise ValueError('AND_ELIM_PREMISE_OR_INDEX')
            f=f0['parts'][k];ctx=set(prev[0]['open_assumptions'])
        elif rule=='IMPLIES_INTRO':
            if len(prev)!=1:raise ValueError('IMPLIES_INTRO_SHAPE')
            exact(prm,('assumption_id',));h=prm['assumption_id'];ctx=set(prev[0]['open_assumptions'])
            if type(h) is not str or h not in ctx or h not in bindings:
                raise ValueError('UNJUSTIFIED_HYPOTHESIS_DISCHARGE')
            f={'tag':'implies','antecedent':bindings[h],'consequent':prev[0]['formula']}
            ctx.remove(h)
        elif rule=='MODUS_PONENS':
            if len(prev)!=2 or prm is not None:raise ValueError('MP_SHAPE')
            f0=prev[0]['formula']
            if f0['tag']!='implies' or not same(f0['antecedent'],prev[1]['formula']):
                raise ValueError('MP_NOT_JUSTIFIED')
            f=f0['consequent'];ctx=set(prev[0]['open_assumptions'])|set(prev[1]['open_assumptions'])
        elif rule=='CONCORDANCE':
            if len(prev)!=2 or prm is not None:raise ValueError('CONCORDANCE_SHAPE')
            if not same(prev[0]['formula'],prev[1]['formula']):
                raise ValueError('CONCORDANCE_FORMULA_MISMATCH')
            f=prev[0]['formula'];ctx=set(prev[0]['open_assumptions'])|set(prev[1]['open_assumptions'])
        else:raise ValueError('UNKNOWN_RULE')
    old.formula(f)
    expected={'formula':f,'open_assumptions':sorted(ctx)}
    if not same(row['claim'],expected):raise ValueError('CHANGED_NODE_CLAIM_FALSE:'+nid)
    return expected


def _audit_new_nodes(before,after):
    old_map={row['id']:row for row in before['nodes']}
    # Full baseline was checked, so these states are authenticated within this call.
    verified_old_states={k:v['claim'] for k,v in old_map.items()}
    new_ids=set(); states={};deps_map={};bindings={};recomputed=set();reused=set()
    leaves_new=0;native_new_replays=0
    for row in after['nodes']:
        exact(row,('id','rule','deps','payload','params','claim'))
        nid,rule,deps=row['id'],row['rule'],row['deps']
        if type(nid) is not str or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}',nid) or nid in new_ids:
            raise ValueError('INVALID_OR_DUPLICATED_NEW_NODE_ID')
        if type(rule) is not str or rule not in old.RULES:raise ValueError('UNRECOGNIZED_NEW_RULE')
        if (type(deps) is not list or len(deps)>old.DEP_CAP or
            len(deps)!=len(set(deps)) or any(type(x) is not str or x not in states for x in deps)):
            raise ValueError('NEW_DAG_DEPENDENCY_OR_CYCLE')
        new_ids.add(nid);deps_map[nid]=deps
        row_old=old_map.get(nid)
        identical=(row_old is not None and same(row_old,row))
        stale=not identical or any(dep in recomputed for dep in deps)
        if rule=='M25_NATIVE':
            leaves_new+=1
            if type(row['payload']) is not dict:raise ValueError('NATIVE_PAYLOAD_INVALID')
            # Reconstruct context names from the exact pinned M25 source;
            # for unchanged rows, this source has already been fully certified.
            b=old.bindings_of_m25(row['payload'],nid)
            for k,v in b.items():
                if k in bindings:raise ValueError('COLLIDING_M25_CONTEXT')
                bindings[k]=v
        elif rule=='ASSUME_LITERAL':
            if nid in bindings:raise ValueError('COLLIDING_ASSUMPTION_ID')
            bindings[nid]=row['payload']
        if stale:
            states[nid]=_rule_eval(row,states,bindings)
            recomputed.add(nid)
            if rule=='M25_NATIVE':native_new_replays+=1
        else:
            # Typed equality of the ENTIRE row, not a hash-only claim.
            # All deps are unchanged, and old M26 checked this node fully.
            states[nid]=verified_old_states[nid]
            reused.add(nid)
    if not 1<=leaves_new<=old.NATIVE_CAP:raise ValueError('M26_NATIVE_COUNT_BUDGET')
    if after['root'] not in states:raise ValueError('AFTER_ROOT_MISSING')
    expected_root=states[after['root']]
    root_ctx=expected_root['open_assumptions']
    ledger=[{'id':k,'formula':bindings[k]} for k in root_ctx]
    for item in ledger:old.formula(item['formula'])
    new_status='CONDITIONAL' if root_ctx else 'CLOSED'
    if (not same(after['root_claim'],expected_root) or after['proof_status']!=new_status
        or not same(after['assumption_ledger'],ledger)):
        raise ValueError('AFTER_ROOT_CLAIM_OR_ASSUMPTIONS_FALSE')
    required={after['root']};todo=[after['root']]
    while todo:
        for x in deps_map[todo.pop()]:
            if x not in required:required.add(x);todo.append(x)
    expo=after['export']
    old.exact(expo,('schema','method','parent_commit','parent_graph_sha256','nodes','root',
                   'root_claim','proof_status','assumption_ledger','minimality','scope_guards','export_sha256'))
    if (expo['schema']!=old.EXPORT_SCHEMA or expo['method']!=old.METHOD or expo['parent_commit']!=old.PARENT
        or expo['parent_graph_sha256']!=after['graph_sha256']
        or expo['minimality']!='EXACT_FIXED_DEPENDENCY_ANCESTOR_CLOSURE'
        or not same(expo['scope_guards'],old.GUARDS) or expo['root']!=after['root']):
        raise ValueError('AFTER_EXPORT_CONTRACT_CHANGED')
    if expo['export_sha256']!=old.digest({k:v for k,v in expo.items() if k!='export_sha256'}):
        raise ValueError('AFTER_EXPORT_SHA_CHANGED')
    core=[n for n in after['nodes'] if n['id'] in required]
    if (not same(expo['nodes'],core) or not same(expo['root_claim'],expected_root)
        or expo['proof_status']!=new_status or not same(expo['assumption_ledger'],ledger)):
        raise ValueError('AFTER_EXPORTED_CORE_NOT_FIXED_DEPENDENCY_CLOSURE')
    # Full delta classification; old IDs that disappear are never blindly
    # transferred to new graph. Edits with same names invalidate descendants.
    removed=set(old_map)-new_ids
    added=new_ids-set(old_map)
    new_map={row['id']:row for row in after['nodes']}
    modified={nid for nid in new_ids & set(old_map) if not same(old_map[nid],new_map[nid])}
    ledger_reuse=[]
    for nid in sorted(reused):
        row=old_map[nid]
        payload=row['payload']
        ledger_reuse.append({'id':nid,'node_sha256':sha(row),
                             'verified_claim_sha256':sha(row['claim']),
                             'native_source_sha256':sha(payload) if row['rule']=='M25_NATIVE' else None,
                             'trust_epoch':TRUST_EPOCH})
    difference={'added':sorted(added),'removed':sorted(removed),'modified':sorted(modified),
                'recomputed':sorted(recomputed),'reused':sorted(reused)}
    if old.same(before['root_claim'],after['root_claim']):kind='SAME_THEOREM'
    elif before['proof_status']!=after['proof_status']:kind='PROOF_STATUS_CHANGED'
    else:kind='THEOREM_OR_ASSUMPTIONS_CHANGED'
    result={'before_graph_sha256':before['graph_sha256'],
            'after_graph_sha256':after['graph_sha256'],
            'before_export_sha256':before['export']['export_sha256'],
            'after_export_sha256':after['export']['export_sha256'],
            'before_root_claim':before['root_claim'],'after_root_claim':expected_root,
            'before_status':before['proof_status'],'after_status':new_status,
            'change_kind':kind,'old_node_count':len(before['nodes']),
            'new_node_count':len(after['nodes']),'recomputed_count':len(recomputed),
            'reused_count':len(reused),'changed_m25_leaf_replays':native_new_replays,
            'baseline_reverified_in_this_invocation':True,'full_after_oracle_run':False}
    return difference,ledger_reuse,result


def audit(doc):
    exact(doc,RECORD_FIELDS)
    if (doc['schema']!=SCHEMA or doc['method']!=METHOD or doc['parent_commit']!=PARENT
        or doc['trust_epoch']!=TRUST_EPOCH or not same(doc['scope_guards'],GUARDS)):
        raise ValueError('M27_SCHEMA_TRUST_OR_SCOPE_PROMOTION')
    trusted_epoch()
    before=doc['before'];after=doc['after']
    _old_graph_proof(before)
    _validate_new_envelope(after,before)
    diff,ledger,result=_audit_new_nodes(before,after)
    if not same(doc['diff'],diff) or not same(doc['reuse_ledger'],ledger):
        raise ValueError('FALSE_DIRTY_SET_OR_REUSE_LEDGER')
    if not same(doc['result'],result):raise ValueError('FALSE_RECERTIFICATION_RESULT')
    if doc['receipt_sha256']!=sha({k:v for k,v in doc.items() if k!='receipt_sha256'}):
        raise ValueError('OUTER_RECEIPT_SHA_MISMATCH')
    return result


def verify(doc):
    try:
        result=audit(doc)
        return Verdict(True,('PASS | after='+result['after_status']+
                   ' | recomputed='+str(result['recomputed_count'])+
                   ' reused='+str(result['reused_count'])+
                   ' | M25_new_leaf_replays='+str(result['changed_m25_leaf_replays'])+
                   ' | baseline_full_replay=true | full_after_oracle=false'),result['after_status'])
    except (ValueError,TypeError,KeyError,ArithmeticError,IndexError,AssertionError,
            RecursionError,OverflowError,ZeroDivisionError,AttributeError,OSError,UnicodeError) as err:
        return Verdict(False,'REJECT | '+type(err).__name__+': '+str(err))
