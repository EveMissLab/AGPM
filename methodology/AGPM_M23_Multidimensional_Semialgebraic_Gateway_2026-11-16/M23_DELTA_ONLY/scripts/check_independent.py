"""Recompute every M23 fixed receipt and source-status inventory."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from agpm_m23 import poly as p
from agpm_m23.producer import status
from agpm_m23.independent_checker import verify

def run():
    j=json.loads((ROOT/'evidence/M23_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    k=json.loads((ROOT/'evidence/M23_CASE_INDEX.json').read_text('utf-8'))
    p.exact(j,('schema','items'));p.exact(k,('schema','cases'))
    if j['schema']!='agpm-m23-fixed-receipts-v1' or k['schema']!='agpm-m23-case-index-v1':raise ValueError('INDEX_SCHEMA')
    rows=j['items'];items=k['cases']
    if len(rows)!=30 or len(items)!=34:raise ValueError('INVENTORY_COUNT_CHANGED')
    if len(set(a['source_id'] for a in items))!=34:raise ValueError('DUPLICATE_SOURCE_ID')
    certs={}
    for row in rows:
        p.exact(row,('source_id','receipt'))
        if row['source_id'] in certs:raise ValueError('DUPLICATE_RECEIPT')
        v=verify(row['receipt'])
        if not v.accepted:raise ValueError('CHECKER_REJECTION:'+row['source_id']+':'+v.detail)
        if row['source_id']!=row['receipt']['source']['source_id']:raise ValueError('SOURCE_RECEIPT_ID_MISMATCH')
        certs[row['source_id']]=row['receipt']
    kinds={}
    for item in items:
        fixture=ROOT/'fixtures'/f"{item['source_id']}.json"
        obj=json.loads(fixture.read_text('utf-8'))
        if p.sha(obj['source'])!=item['source_sha256'] or obj['mode']!=item['mode']:
            raise ValueError('FIXTURE_FINGERPRINT_OR_MODE')
        response=status(obj['source'],obj['mode'],obj['witness'])
        if response['status']!=item['status'] or response.get('reason')!=item['reason']:
            raise ValueError('SOURCE_STATUS_CHANGED')
        if item['status']=='CERTIFIED':
            if not p.encoded(response['receipt'])==p.encoded(certs[item['source_id']]):raise ValueError('RECEIPT_CHANGED')
            kind=response['receipt']['mode'];kinds[kind]=kinds.get(kind,0)+1
        elif item['status']!='UNKNOWN' or item['source_id'] in certs:raise ValueError('UNKNOWN_CLAIM_PROMOTED')
    print('M23_INDEPENDENT: PASS | cases=34 | certificates=30 | UNKNOWN=4 | modes='+str(dict(sorted(kinds.items())))+' | general_CAD=false')
    return True
if __name__=='__main__':run()
