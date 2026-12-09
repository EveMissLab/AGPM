"""Receipt acceptance from original sources by a verifier independent of the producer."""
from __future__ import annotations
from pathlib import Path
import json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m17 import independent_checker as m17
from agpm_m17 import _m16_checker_ref as b
from agpm_m17.m15_bridge_checker import verify_bridge

def check():
    data=json.loads((ROOT/'evidence/M17_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    if data['schema']!='agpm-m17-reference-receipts-v1':raise ValueError('SCHEMA')
    items=data['cases']; names={p.stem for p in (ROOT/'fixtures').glob('*.json')}
    if type(items) is not list or len(items)!=56 or set(q['case_id'] for q in items)!=names:raise ValueError('CASE_SET')
    docs={}
    cells=0; roots=0
    for item in items:
        name=item['case_id'];src=json.loads((ROOT/'fixtures'/(name+'.json')).read_text('utf-8'))
        receipt=item['receipt']
        if not b.typed_equal(receipt['source'],src):raise ValueError('WRONG_SOURCE_'+name)
        verdict=m17.verify(receipt)
        if not verdict.accepted:raise ValueError(name+':'+verdict.detail)
        docs[name]=receipt
        roots+=len(receipt['proof']['x_root_intervals'])
        cells+=sum(len(q['cells']) for q in receipt['proof']['x_cells'])
    bridge=json.loads((ROOT/'evidence/M17_M15_BRIDGE_RECEIPTS.json').read_text('utf-8'))
    if bridge['strict_nonclaim']!={'m15_proves_two_dimensional_cad':False,'general_cad':False} or len(bridge['entries'])!=9:raise ValueError('M15_BRIDGE_SCHEMA')
    for row in bridge['entries']:
        ok,why=verify_bridge(docs[row['case_id']],row['bridge'])
        if not ok:raise ValueError('M15_BRIDGE_REJECTED:'+why)
    print(f'M17_INDEPENDENT: PASS | receipts=56 | algebraic_x_roots={roots} | two_dimensional_cells={cells} | M15_bridges=9 | standard_library_exact=true | general_CAD=false')
    return 56,roots,cells

if __name__=='__main__':check()
