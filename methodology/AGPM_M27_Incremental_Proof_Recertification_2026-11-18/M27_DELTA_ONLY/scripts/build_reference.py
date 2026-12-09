"""Deterministic M27 reference version pairs and independent recertification.

The untrusted fixture factory uses the original M26 builder. The verifier is
always called on its output. No network, no third-party libraries.
"""
from __future__ import annotations
import sys,json
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[0:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m26.producer import Builder
from agpm_m26.independent_checker import verify as check_m26
from agpm_m27.versions import rebuild,native_replace_candidate
from agpm_m27.producer import make
from agpm_m27.independent_checker import verify
from agpm_m24.semantics import canonical


def base_cases():
    return {path.stem:json.loads(path.read_text('utf8')) for path in
            sorted((ROOT/'fixtures/m26_native').glob('*.json'),key=lambda p:p.name)}


def examples(originals):
    names=sorted(originals);out=[]
    leaf=next(r['payload'] for r in originals['M26_NATIVE_M25_GE_ZERO']['nodes'] if r['rule']=='M25_NATIVE')
    side=next(r['payload'] for r in originals['M26_NATIVE_M25_CONST_TRUE_FORALL']['nodes'] if r['rule']=='M25_NATIVE')
    for i,name in enumerate(names):
        before=originals[name]
        k=i%6
        if k==0:after=rebuild(before,append_alias=1);kind='APPEND_ROOT_ALIAS'
        elif k==1:after=rebuild(before,append_alias=2);kind='APPEND_ROOT_ALIASES'
        elif k==2:after=rebuild(before,append_side_native=side);kind='ADD_VERIFIED_SIDE_LEAF'
        elif k==3:after=rebuild(before,extra_assume=side['root_claim']['formula']);kind='ADD_OPEN_SIDE_ASSUMPTION'
        elif k==4:after=rebuild(before,append_alias=3);kind='ROOT_DEPENDENCY_EXTENSION'
        else:after=rebuild(before);kind='IDENTICAL_RECERTIFICATION'
        out.append((f'M27_FIXED_{i:02d}',kind,before,after))
    # Changing an old M25 native leaf affects the dependent theorem formula;
    # the builder adjusts every dependent claim instead of forging them.
    natives=[n for n in names if n.startswith('M26_NATIVE_') and
             sum(1 for row in originals[n]['nodes'] if row['rule']=='M25_NATIVE')==1]
    donors=['M26_NATIVE_M25_GE_ZERO','M26_NATIVE_M25_GE_ONE',
            'M26_NATIVE_M25_LT_ONE','M26_NATIVE_M25_QUAD_GE_ONE',
            'M26_NATIVE_M25_CONST_FALSE_FORALL','M26_NATIVE_M25_GE_HALF']
    for i,name in enumerate(natives[:12]):
        donor=originals[donors[i%len(donors)]]
        doc=next(row['payload'] for row in donor['nodes'] if row['rule']=='M25_NATIVE')
        if doc==next(row['payload'] for row in originals[name]['nodes'] if row['rule']=='M25_NATIVE'):
            doc=next(row['payload'] for row in originals['M26_NATIVE_M25_LE_NEG_ONE']['nodes'] if row['rule']=='M25_NATIVE')
        after=native_replace_candidate(originals[name],doc)
        out.append((f'M27_NATIVE_EDIT_{i:02d}','EDIT_M25_NATIVE',originals[name],after))
    # Remove independent, previously certified but irrelevant side branches.
    orphan_names=[name for name in names if any(n['id']=='ORPHAN' for n in originals[name]['nodes'])]
    for i,name in enumerate(orphan_names[:4]):
        old=originals[name]
        after=rebuild(old,drop_ids=('ORPHAN','NOISE'))
        out.append((f'M27_REMOVE_{i:02d}','REMOVE_IRRELEVANT_BRANCH',old,after))
    # Changing root status requires a *verified native ancestor* in the export.
    # We use two certified M25 native leaves: one closed, one conditional.
    cond=next(row['payload'] for row in originals['M26_SCOPED_M25_LE_ONE_CONDITIONAL']['nodes'] if row['rule']=='M25_NATIVE')
    b=Builder('M27RootStatusSwitch')
    b.native('FACT',side); b.native('SEED',cond)
    old=b.finish('FACT');new=b.finish('SEED')
    out.append(('M27_STATUS_CLOSED_TO_CONDITIONAL','ROOT_STATUS_CHANGE',old,new))
    b=Builder('M27AssumptionDischarge')
    b.native('FACT',side);b.native('SEED',cond);old=deepcopy(b.finish('SEED'))
    b.implies('DISCHARGE','SEED','SEED::H');new=b.finish('DISCHARGE')
    out.append(('M27_STATUS_CONDITIONAL_TO_CLOSED','LEGAL_DISCHARGE',old,new))
    # Same mathematical conclusion but different dependency edge is still dirty.
    b=Builder('M27EdgeRetarget')
    b.native('FACT',side);b.alias('A','FACT');b.alias('B','A')
    old=b.finish('B')
    b2=Builder('M27EdgeRetarget')
    b2.native('FACT',side);b2.alias('A','FACT');b2.alias('B','FACT')
    new=b2.finish('B')
    out.append(('M27_EDGE_RETARGET','SAME_CONCLUSION_CHANGED_EDGE',old,new))
    # Topological reorder of independent sources permits byte-identical node reuse.
    b=Builder('M27IndependentOrder')
    b.native('FACT',side);b.native('SEED',cond);b.alias('END','FACT')
    old=b.finish('END')
    b2=Builder('M27IndependentOrder')
    b2.native('SEED',cond);b2.native('FACT',side);b2.alias('END','FACT')
    new=b2.finish('END')
    out.append(('M27_TOPO_REORDER','INDEPENDENT_TOPOLOGICAL_REORDER',old,new))
    assert len(out)==63,len(out)
    return out


def generate():
    originals=base_cases()
    if len(originals)!=43:raise ValueError('M26_FIXTURE_COUNT_CHANGED')
    cases=[];counts={'cases':0,'closed':0,'conditional':0,'modified_native':0,'status_changes':0,
                     'old_nodes':0,'new_nodes':0,'recomputed':0,'reused':0,'deleted':0,'changed_leaf_replays':0}
    for name,kind,before,after in examples(originals):
        if not check_m26(before).accepted:raise ValueError('BAD_BASELINE:'+name)
        oracle=check_m26(after)
        if not oracle.accepted:raise ValueError('FULL_AFTER_ORACLE_REJECTED:'+name+' '+oracle.detail)
        receipt=make(before,after)
        checked=verify(receipt)
        if not checked.accepted:raise ValueError('M27_INDEPENDENT_REJECTED:'+name+' '+checked.detail)
        r=receipt['result'];counts['cases']+=1
        counts['closed']+=(r['after_status']=='CLOSED');counts['conditional']+=(r['after_status']=='CONDITIONAL')
        counts['modified_native']+=(kind=='EDIT_M25_NATIVE')
        counts['status_changes']+=(r['before_status']!=r['after_status'])
        counts['old_nodes']+=r['old_node_count'];counts['new_nodes']+=r['new_node_count']
        counts['recomputed']+=r['recomputed_count'];counts['reused']+=r['reused_count']
        counts['deleted']+=len(receipt['diff']['removed'])
        counts['changed_leaf_replays']+=r['changed_m25_leaf_replays']
        cases.append({'case':name,'kind':kind,'receipt':receipt})
    (ROOT/'evidence/M27_REFERENCE_RECEIPTS.json').write_bytes(canonical({'schema':'agpm-m27-reference-v1','parent_commit':'dd59a03e62b0abeef12d71e389a4c4b92a2e69c4','cases':cases,'summary':counts}))
    index=[{'case':row['case'],'kind':row['kind'],'status':row['receipt']['result']['after_status'],
            'before_sha256':row['receipt']['before']['graph_sha256'],'after_sha256':row['receipt']['after']['graph_sha256'],
            'receipt_sha256':row['receipt']['receipt_sha256'],
            'recomputed':row['receipt']['result']['recomputed_count'],
            'reused':row['receipt']['result']['reused_count']} for row in cases]
    (ROOT/'evidence/M27_CASE_INDEX.json').write_bytes(canonical({'schema':'agpm-m27-case-index-v1','cases':index,'summary':counts}))
    print('M27_BUILD_REFERENCE: PASS |',counts)
    return counts

if __name__=='__main__':generate()
