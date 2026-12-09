"""AGPM–M25 fail-closed checker of conditional, multi-module proof DAGs.

NEVER imports M25 producer. Every native receipt is replayed by the pinned
independent checker of its own release. Formula/assumption inference and the
M13<->M15 and M15<->M22 transformations are a NEW explicit trust base.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
import re
from agpm_m13 import independent_checker as c13
from agpm_m15 import independent_checker as c15
from agpm_m22 import independent_checker as c22
from agpm_m24 import independent_checker as c24
from agpm_m24.semantics import typed_equal,canonical
from .semantics import (source_hash15,source_hash22,hash13,literal,
                        check_m15_m13,check_m15_m22)

SCHEMA='agpm-m25-conditional-semantic-proof-graph-v1'
METHOD='PINNED_M13_M15_M22_M24_TYPED_SEQUENT_DAG'
PARENT='46144a6bcf695b1b91702a38b354898630812162'
GUARDS={'general_cad':False,'complete_multivariate_qe':False,'lean_coq_checked':False,
        'rh_proved':False,'grh_proved':False,'bsd_proved':False,
        'unchecked_assumptions_promoted':False,'m13_m21_unified':False,
        'arbitrary_semantic_translation':False,'forall_exists_interchange':False,
        'source_hash_is_semantic_proof':False,'finite_sampling_is_proof':False}
NATIVE={'M13_NATIVE','M15_NATIVE','M22_NATIVE','M24_NATIVE'}
TRANSPORT={'M13_TO_M15','M15_TO_M22','M22_TO_M15'}
RULES=NATIVE|TRANSPORT|{'ASSUME_M15','CONCORDANCE','AND_INTRO','IMPLIES_INTRO','MODUS_PONENS'}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str
    status:str='REJECTED'


def exact(obj,ks):
    if type(obj) is not dict or set(obj)!=set(ks):raise ValueError('BAD_EXACT_KEYS')


def same(x,y):return typed_equal(x,y)


def with_context(f,ctx):
    return {'formula':f,'open_assumptions':sorted(ctx)}


def native15(r):
    if not c15.verify(r).accepted:raise ValueError('M15_NATIVE_NOT_VERIFIED')
    s=r['source'];v=r['result'];return literal('M15',source_hash15(s),s['quantifier'],v['truth'])


def native22(r):
    if not c22.verify(r).accepted:raise ValueError('M22_NATIVE_NOT_VERIFIED')
    s=r['source'];v=r['result'];return literal('M22',source_hash22(s),s['quantifier'],v['truth'])


def native13(r,s):
    if not c13.check(s,r).accepted:raise ValueError('M13_NATIVE_NOT_VERIFIED')
    if r['mode'] not in ('GLOBAL_WITNESS','GLOBAL_DISJOINT'):
        raise ValueError('M13_UNSUPPORTED_MODE_FOR_EXISTENTIAL_FACT')
    return literal('M13',hash13(s),'EXISTS',r['mode']=='GLOBAL_WITNESS')


def native24(r):
    if not c24.verify(r).accepted:raise ValueError('M24_NATIVE_NOT_VERIFIED')
    cr=r['root_claim']
    if cr['kind']!='M24_CROSS_VERIFIED_EXISTENTIAL' or type(cr['value']) is not bool:
        raise ValueError('M24_CONJUNCT_OR_PROJECT_NOT_M22_EXISTENCE')
    found=[n for n in r['nodes'] if n['rule']=='M22_NATIVE']
    if len(found)!=1:raise ValueError('M24_EXPECTS_ONE_M22_NATIVE_SOURCE')
    c=native22(found[0]['receipt'])
    if c['value']!=cr['value'] or c['source_sha256']!=cr['m22_source_sha256'] or c['quantifier']!='EXISTS':
        raise ValueError('M24_ROOT_NOT_EQUAL_NATIVE_M22_EXISTENCE')
    return c


def _formula_depth(f,level=0):
    if level>10:raise ValueError('FORMULA_DEPTH_LIMIT')
    if type(f) is not dict:raise ValueError('FORMULA_SHAPE')
    if f.get('tag')=='literal':
        exact(f,('tag','system','source_sha256','quantifier','value'))
        literal(f['system'],f['source_sha256'],f['quantifier'],f['value'])
    elif f.get('tag')=='implies':
        exact(f,('tag','antecedent','consequent'))
        _formula_depth(f['antecedent'],level+1);_formula_depth(f['consequent'],level+1)
    elif f.get('tag')=='and':
        exact(f,('tag','parts'))
        if type(f['parts']) is not list or not 2<=len(f['parts'])<=4:
            raise ValueError('CONJUNCTION_SHAPE')
        for p in f['parts']:_formula_depth(p,level+1)
    else:raise ValueError('UNSUPPORTED_LOGICAL_CONNECTIVE')


def audit(doc):
    exact(doc,('schema','method','parent_commit','graph_id','nodes','root',
               'root_claim','graph_sha256','proof_status','scope_guards'))
    if doc['schema']!=SCHEMA or doc['method']!=METHOD or doc['parent_commit']!=PARENT or not same(doc['scope_guards'],GUARDS):
        raise ValueError('SCHEMA_SCOPE_OR_PARENT_PROMOTION')
    if type(doc['graph_id']) is not str or not re.fullmatch('[A-Za-z0-9_]{1,64}',doc['graph_id']):
        raise ValueError('GRAPH_ID_INVALID')
    src=dict(doc);src.pop('graph_sha256')
    if type(doc['graph_sha256']) is not str or doc['graph_sha256']!=sha256(canonical(src)).hexdigest():
        raise ValueError('GRAPH_SHA_MISMATCH')
    nodes=doc['nodes'];root=doc['root']
    if type(nodes) is not list or not 3<=len(nodes)<=48 or type(root) is not str:
        raise ValueError('GRAPH_SIZE_OR_ROOT_TYPE')
    done={}; refs={};assumptions={};deps={};native_counts=dict.fromkeys(sorted(NATIVE),0);transports=0
    for n in nodes:
        exact(n,('id','rule','deps','receipt','params','claim'))
        nid,rule,dep=n['id'],n['rule'],n['deps']
        if type(nid) is not str or not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,63}',nid) or nid in done:
            raise ValueError('NODE_DUPLICATE_OR_INVALID_ID')
        if type(rule) is not str or rule not in RULES or type(dep) is not list or len(dep)!=len(set(dep)) or any(type(d) is not str or d not in done for d in dep):
            raise ValueError('UNREGISTERED_RULE_CYCLE_OR_MISSING_DEPS')
        pr=n['params']; receipt=n['receipt']; cs=[done[d] for d in dep]
        if rule in NATIVE:
            if dep:raise ValueError('NATIVE_MUST_BE_LEAF')
            if rule=='M13_NATIVE':
                exact(pr,('source',))
                if type(receipt) is not dict:raise ValueError('M13_RECEIPT_MISSING')
                out=native13(receipt,pr['source'])
            else:
                if pr is not None or type(receipt) is not dict:raise ValueError('NATIVE_SHAPE')
                out={'M15_NATIVE':native15,'M22_NATIVE':native22,'M24_NATIVE':native24}[rule](receipt)
            f=out; ctx=set();native_counts[rule]+=1
        elif rule=='ASSUME_M15':
            if dep or receipt is not None:raise ValueError('ASSUMPTION_MUST_BE_LEAF')
            exact(pr,('source','value'))
            if type(pr['value']) is not bool:raise ValueError('HYPOTHESIS_POLARITY')
            s=pr['source'];sh=source_hash15(s)
            f=literal('M15',sh,s['quantifier'],pr['value'])
            assumptions[nid]=f;ctx={nid}
        elif rule in TRANSPORT:
            if len(dep)!=1 or receipt is not None:raise ValueError('TRANSPORT_SHAPE')
            exact(pr,('m15_source','target_source'))
            src15=pr['m15_source'];target=pr['target_source'];inp=cs[0]['formula']
            if inp.get('tag')!='literal':raise ValueError('TRANSPORT_REQUIRES_LITERAL')
            if rule=='M15_TO_M22':
                check_m15_m22(src15,target)
                if inp['system']!='M15' or inp['source_sha256']!=source_hash15(src15) or inp['quantifier']!=src15['quantifier']:
                    raise ValueError('M15_INPUT_CLAIM_WRONG')
                f=literal('M22',source_hash22(target),inp['quantifier'],inp['value'])
            elif rule=='M22_TO_M15':
                check_m15_m22(src15,target)
                if inp['system']!='M22' or inp['source_sha256']!=source_hash22(target) or inp['quantifier']!=src15['quantifier']:
                    raise ValueError('M22_INPUT_CLAIM_WRONG')
                f=literal('M15',source_hash15(src15),inp['quantifier'],inp['value'])
            else:
                check_m15_m13(src15,target)
                if inp['system']!='M13' or inp['source_sha256']!=hash13(target) or inp['quantifier']!='EXISTS':
                    raise ValueError('M13_INPUT_CLAIM_WRONG')
                f=literal('M15',source_hash15(src15),'EXISTS',inp['value'])
            ctx=set(cs[0]['open_assumptions']);transports+=1
        elif rule=='CONCORDANCE':
            if len(dep)!=2 or receipt is not None or pr is not None:
                raise ValueError('CONCORDANCE_SHAPE')
            if not same(cs[0]['formula'],cs[1]['formula']):raise ValueError('INCONSISTENT_CLAIMS')
            f=cs[0]['formula'];ctx=set(cs[0]['open_assumptions'])|set(cs[1]['open_assumptions'])
        elif rule=='AND_INTRO':
            if receipt is not None or pr is not None or not 2<=len(dep)<=4:raise ValueError('AND_INTRO_SHAPE')
            f={'tag':'and','parts':[c['formula'] for c in cs]}
            ctx=set().union(*(set(c['open_assumptions']) for c in cs))
        elif rule=='IMPLIES_INTRO':
            if receipt is not None or len(dep)!=1:raise ValueError('IMPLIES_SHAPE')
            exact(pr,('assumption_id',))
            aid=pr['assumption_id']
            if type(aid) is not str or aid not in assumptions or aid not in cs[0]['open_assumptions']:
                raise ValueError('FALSE_ASSUMPTION_DISCHARGE')
            f={'tag':'implies','antecedent':assumptions[aid], 'consequent':cs[0]['formula']}
            ctx=set(cs[0]['open_assumptions'])-{aid}
        elif rule=='MODUS_PONENS':
            if receipt is not None or pr is not None or len(dep)!=2:raise ValueError('MP_SHAPE')
            impl=cs[0]['formula'];fact=cs[1]['formula']
            if impl.get('tag')!='implies' or not same(impl['antecedent'],fact):
                raise ValueError('MP_ANTECEDENT_MISMATCH')
            f=impl['consequent'];ctx=set(cs[0]['open_assumptions'])|set(cs[1]['open_assumptions'])
        _formula_depth(f)
        expected=with_context(f,ctx)
        if not same(n['claim'],expected):raise ValueError('FALSIFIED_JUDGEMENT:'+nid)
        done[nid]=expected;refs[nid]=n;deps[nid]=dep
    if root not in done:raise ValueError('MISSING_ROOT')
    seen=set()
    def walk(nid):
        if nid in seen:return
        seen.add(nid)
        for d in deps[nid]:walk(d)
    walk(root)
    if len(seen)!=len(nodes):raise ValueError('ORPHAN_PROOF_NODE')
    if sum(native_counts.values())<1 or transports<1:
        raise ValueError('REQUIRES_VERIFIED_NATIVE_AND_SEMANTIC_TRANSPORT')
    root_claim=done[root]
    status='CLOSED' if not root_claim['open_assumptions'] else 'CONDITIONAL'
    if doc['proof_status']!=status or not same(doc['root_claim'],root_claim):
        raise ValueError('FALSE_CLOSED_OR_ROOT_CLAIM')
    return status,root_claim,native_counts,transports,len(nodes)


def verify(doc):
    try:
        status,claim,native_counts,transports,n=audit(doc)
        return Verdict(True,'PASS | status='+status+' | nodes='+str(n)+' | transports='+str(transports)+
                       ' | native='+str({k:v for k,v in native_counts.items() if v}),status)
    except (TypeError,ValueError,KeyError,ArithmeticError,OverflowError,ZeroDivisionError,
            IndexError,AssertionError,RecursionError,AttributeError) as e:
        return Verdict(False,'REJECT | '+type(e).__name__+': '+str(e),'REJECTED')
