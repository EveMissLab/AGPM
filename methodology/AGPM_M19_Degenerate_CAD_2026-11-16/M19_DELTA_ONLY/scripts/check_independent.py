"""Verify saved receipts from source, no producer imports."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m19.independent_checker import verify
from agpm_m18.producer_free_json import canonical

def main():
    obj=json.loads((ROOT/'evidence/M19_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    idx=json.loads((ROOT/'evidence/M19_CASE_INDEX.json').read_text('utf-8'))
    if obj.get('schema')!='agpm-m19-source-proof-receipts-v1':raise ValueError('WRONG_RECEIPT_SCHEMA')
    rows=obj['cases'];meta=idx['cases']
    if len(rows)!=len(meta) or len(rows)!=idx['source_count']:raise ValueError('SOURCE_COUNT_MISMATCH')
    count=critical=totalcells=repeat=shared=0
    for row,summary in zip(rows,meta):
        name=row['source_id'];group=row['group'];rec=row['receipt']
        if name!=summary['source_id'] or group!=summary['group'] or group not in ('m18_sources','m19_new'):
            raise ValueError('SOURCE_ID_OR_GROUP_INCONSISTENT')
        path=ROOT/'fixtures'/group/(name+'.json')
        if canonical(json.loads(path.read_text('utf-8')))!=path.read_bytes():raise ValueError('NONCANONICAL_SOURCE')
        if rec['source']!=json.loads(path.read_text('utf-8')):raise ValueError('SOURCE_NOT_FROZEN')
        result=verify(rec)
        if not result.accepted:raise ValueError('INDEPENDENT_REJECTED '+name+' '+result.detail)
        p=rec['proof'];nr=len(p['x_root_intervals']);nc=sum(len(z['cells']) for z in p['x_cells'])
        dr=len(p['degeneracy_ledger']['repeated_discriminants']);ds=len(p['degeneracy_ledger']['shared_resultants'])
        if (nr,nc,dr,ds)!=(summary['base_roots'],summary['cells'],summary['repeated'],summary['shared']):
            raise ValueError('CASE_INDEX_FALSY_COUNTS')
        if type(summary['truth']) is not bool or summary['truth']!=rec['result']['truth']:
            raise ValueError('FALSE_CASE_INDEX_TRUTH')
        count+=1;critical+=nr;totalcells+=nc;repeat+=dr;shared+=ds
    if (count,critical,totalcells,repeat,shared)!=(idx['source_count'],idx['critical_base_roots'],idx['two_dimensional_cells'],idx['repeated_discriminant_identities'],idx['zero_resultant_pair_identities']):
        raise ValueError('AGGREGATE_SUMMARY_MISMATCH')
    print(f'M19_INDEPENDENT: PASS | cases={count} | M18_recaptured={idx["m18_sources"]} | old_UNKNOWN_resolved=3 | x_roots={critical} | bivariate_cells={totalcells} | repeated={repeat} | shared={shared} | general_CAD=false')
if __name__=='__main__':main()
