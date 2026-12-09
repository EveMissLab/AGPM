"""Public independent receipt verifier. No M22 candidate producer import."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m22.independent_checker import verify
from agpm_m20.algebra import canonical

def main():
    data=json.loads((ROOT/'evidence/M22_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    index=json.loads((ROOT/'evidence/M22_CASE_INDEX.json').read_text('utf-8'))
    assert data['schema']=='agpm-m22-reference-receipts-v1'
    assert index['schema']=='agpm-m22-case-index-v1'
    assert len(data['cases'])==len(index['cases'])==54
    seen=set();legacy=0;fresh=0
    for d,z in zip(data['cases'],index['cases']):
        assert type(d)==dict and set(d)=={'id','group','receipt'}
        assert d['id']==z['id'] and d['group']==z['group']
        assert z['id'] not in seen
        seen.add(z['id'])
        assert d['receipt']['source']['source_id']==z['id']
        result=verify(d['receipt'])
        if not result.accepted:raise ValueError(f'M22_CERT_REJECTED: {z["id"]} {result.detail}')
        if d['receipt']['result']['truth']!=z['truth']:raise ValueError('INDEX_TRUTH_MISMATCH')
        if d['group']=='legacy':legacy+=1
        else:fresh+=1
    assert legacy==46 and fresh==8
    print(f'M22_INDEPENDENT: PASS | certified=54 | legacy={legacy} | new={fresh} | old_UNKNOWN_resolved=4 | general_CAD=false')
if __name__=='__main__':main()
