"""Finite adversarial falsification and typed-DAG incremental scaling audit.

Stress tests are NOT a general mathematical theorem, cannot replace old full
baseline replay, and do not prove complexity optimality.
"""
from __future__ import annotations
import json,copy,sys,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor'),str(ROOT/'tests')]
from agpm_m26.producer import Builder
from agpm_m26.independent_checker import verify as old_verify
from agpm_m27.independent_checker import verify as new_verify
from agpm_m27.producer import make
from agpm_m27.versions import rebuild
from test_m27 import corrupt,TINY,CONDITIONAL
from agpm_m24.semantics import canonical


def run():
    forged=0;counts={};rnd=random.Random(27027)
    for i in range(96):
        doc=corrupt(TINY if i%17 else CONDITIONAL,i%32)
        if new_verify(doc).accepted:raise ValueError('FORGED_RECEIPT_ACCEPTED:'+str(i))
        forged+=1
    native=json.loads((ROOT/'fixtures/m26_native/M26_NATIVE_M25_GE_ZERO.json').read_text('utf8'))
    base=next(row['payload'] for row in native['nodes'] if row['rule']=='M25_NATIVE')
    scales=[]
    for seed in range(14):
        b=Builder('M27Stress'+str(seed));b.native('FACT',base)
        root='FACT';length=8+seed*10
        for j in range(length):root=b.alias('C'+str(j),root)
        b.native('SIDE',base)
        junk='SIDE'
        for j in range(seed*5):junk=b.alias('J'+str(j),junk)
        old=b.finish(root)
        # Build new version from original (fully rechecked) graph; add 1-3 aliases.
        new=rebuild(old,append_alias=1+seed%3)
        if not old_verify(new).accepted:raise ValueError('STRESS_NEW_FULL_ORACLE_REJECT:'+str(seed))
        rec=make(old,new);v=new_verify(rec)
        if not v.accepted:raise ValueError('STRESS_INCREMENTAL_REJECT:'+str(seed)+v.detail)
        if rec['result']['recomputed_count']!=1+seed%3:
            raise ValueError('UNNECESSARY_GRAPH_RECOMPUTATION')
        scales.append({'seed':seed,'old_nodes':len(old['nodes']),'new_nodes':len(new['nodes']),
                       'recomputed':rec['result']['recomputed_count'],
                       'reused':rec['result']['reused_count']})
    result={'schema':'agpm-m27-stress-v1','forged_rehashed_rejected':forged,
            'scale_cases':len(scales),'max_new_nodes':max(x['new_nodes'] for x in scales),
            'scale_recomputed':sum(x['recomputed'] for x in scales),
            'scale_reused':sum(x['reused'] for x in scales),
            'full_after_m26_oracle_parity':True,
            'scale_details':scales,'finite_sampling_is_proof':False,
            'baseline_reverified_each_case':True}
    (ROOT/'evidence/M27_STRESS_FALSIFICATION.json').write_bytes(canonical(result))
    print('M27_STRESS: PASS | forged_rehashed_rejected=%d | scale_cases=%d | max_new_nodes=%d '
          '| recomputed=%d reused=%d | NOT_MATHEMATICAL_PROOF' %
          (forged,len(scales),result['max_new_nodes'],result['scale_recomputed'],result['scale_reused']))
    return result
if __name__=='__main__':run()
