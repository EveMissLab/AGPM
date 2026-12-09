from __future__ import annotations
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m26.independent_checker import verify
from agpm_m26.export_checker import verify_export

def check():
    obj=json.loads((ROOT/'evidence/M26_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    if obj['schema']!='agpm-m26-reference-v1' or len(obj['cases'])!=43:raise ValueError('REFERENCE_SOURCE_COUNT')
    total=core=pruned=closed=conditional=0
    for q in obj['cases']:
        rec=q['receipt'];a=verify(rec);b=verify_export(rec['export'])
        if not a.accepted or not b.accepted:raise ValueError(f'M26_INDEPENDENT_REJECT {q["case"]}: {a.detail} / {b.detail}')
        if a.status!=q['summary']['status'] or a.status!=b.status:raise ValueError('STATUS_DRIFT')
        count=len(rec['nodes']);small=len(rec['export']['nodes']);total+=count;core+=small;pruned+=count-small
        closed+=(a.status=='CLOSED');conditional+=(a.status=='CONDITIONAL')
    summary={'cases':43,'closed':closed,'conditional':conditional,'full_nodes':total,
             'core_nodes':core,'pruned_nodes':pruned}
    if any(obj['summary'][k]!=v for k,v in summary.items()):raise ValueError('WRONG_SUMMARY')
    print(f'M26_INDEPENDENT: PASS | cases={len(obj["cases"])} CLOSED={closed} CONDITIONAL={conditional} '
          f'full_nodes={total} extracted_nodes={core} pruned={pruned} standalone_replayed=true general_CAD=false')
    return summary
if __name__=='__main__':check()
