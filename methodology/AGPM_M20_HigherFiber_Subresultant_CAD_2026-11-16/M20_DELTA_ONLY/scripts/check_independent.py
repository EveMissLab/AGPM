"""Independent check of every canonical reference, including UNKNOWN separation."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import algebra as a
from agpm_m20.independent_checker import verify
from agpm_m20.producer import status
from build_reference import build

def main():
    raw=(ROOT/'evidence/M20_REFERENCE_RECEIPTS.json').read_bytes()
    ledger=json.loads(raw)
    if a.canonical(ledger)!=raw:raise ValueError('REFERENCE_NOT_CANONICAL')
    if type(ledger) is not dict or set(ledger)!=set(('schema','cases')) or ledger['schema']!='agpm-m20-reference-ledger-v1':
        raise ValueError('REFERENCE_LEDGER_SCHEMA')
    checks=0
    for row in ledger['cases']:
        if row['status']=='CERTIFIED':
            result=verify(row['receipt'])
            if not result.accepted:raise ValueError('REFERENCE_REJECTED '+row['source_id']+': '+result.detail)
            checks+=1
        elif row['status']=='UNKNOWN':
            if set(row)!=set(('source_id','status','reason')):raise ValueError('UNKNOWN_CLAIM_FIELDS')
        else:raise ValueError('UNEXPECTED_LEDGER_STATUS')
    _,index=build()
    recorded=json.loads((ROOT/'evidence/M20_CASE_INDEX.json').read_bytes())
    if not a.typed_equal(index,recorded):raise ValueError('SOURCE_INDEX_CHANGED')
    print(f'M20_INDEPENDENT: PASS | certified={checks} | UNKNOWN={index["status_counts"]["UNKNOWN"]} | base_roots={index["base_real_critical_roots"]} | y_roots={index["vertical_isolated_roots"]} | cells={index["two_dimensional_cells"]} | general_CAD=false')

if __name__=='__main__':main()
