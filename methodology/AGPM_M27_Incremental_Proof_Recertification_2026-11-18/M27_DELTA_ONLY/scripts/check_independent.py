"""Strict independent M27 recertification and full-after-M26 oracle parity."""
from __future__ import annotations
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m27.independent_checker import verify
from agpm_m26.independent_checker import verify as old_verify

def check():
    data=json.loads((ROOT/'evidence/M27_REFERENCE_RECEIPTS.json').read_text('utf8'))
    cases=data['cases'];summary=data['summary']
    if len(cases)!=63 or summary['cases']!=63:raise ValueError('M27_CASE_COUNT_CHANGED')
    totals={'cases':0,'closed':0,'conditional':0,'modified_native':0,'status_changes':0,
            'old_nodes':0,'new_nodes':0,'recomputed':0,'reused':0,'deleted':0,'changed_leaf_replays':0}
    for case in cases:
        rec=case['receipt']
        v=verify(rec);oracle=old_verify(rec['after'])
        if not v.accepted or not oracle.accepted or v.status!=oracle.status:
            raise ValueError('INCREMENTAL_FULL_ORACLE_DISAGREEMENT:'+case['case']+' '+v.detail+' '+oracle.detail)
        res=rec['result'];diff=rec['diff']
        totals['cases']+=1
        totals['closed']+=(res['after_status']=='CLOSED')
        totals['conditional']+=(res['after_status']=='CONDITIONAL')
        totals['modified_native']+=(case['kind']=='EDIT_M25_NATIVE')
        totals['status_changes']+=(res['before_status']!=res['after_status'])
        totals['old_nodes']+=res['old_node_count'];totals['new_nodes']+=res['new_node_count']
        totals['recomputed']+=res['recomputed_count'];totals['reused']+=res['reused_count']
        totals['deleted']+=len(diff['removed'])
        totals['changed_leaf_replays']+=res['changed_m25_leaf_replays']
    if totals!=summary:raise ValueError('M27_FALSIFIED_TOTALS')
    print(f'M27_INDEPENDENT: PASS | pairs={totals["cases"]} | CLOSED={totals["closed"]} '
          f'CONDITIONAL={totals["conditional"]} | after_nodes={totals["new_nodes"]} '
          f'recomputed={totals["recomputed"]} reused={totals["reused"]} '
          f'modified_native={totals["modified_native"]} | full_after_oracle_parity=true | general_CAD=false')
    return totals
if __name__=='__main__':check()
