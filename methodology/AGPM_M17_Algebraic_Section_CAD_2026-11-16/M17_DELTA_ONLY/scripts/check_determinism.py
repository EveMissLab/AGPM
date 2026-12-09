"""Byte-level determinism; checks *candidate* regeneration separately from independent acceptance."""
from __future__ import annotations
from pathlib import Path
import json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m17 import producer
from agpm_m17.m15_bridge import produce_bridge
from build_reference import canon,BRIDGE_NAMES

def check():
    data=json.loads((ROOT/'evidence/M17_REFERENCE_RECEIPTS.json').read_bytes())
    bridge=json.loads((ROOT/'evidence/M17_M15_BRIDGE_RECEIPTS.json').read_bytes())
    cases={item['case_id']:item['receipt'] for item in data['cases']}
    assert len(cases)==56 and len(bridge['entries'])==9
    for name,receipt in cases.items():
        source=json.loads((ROOT/'fixtures'/(name+'.json')).read_bytes())
        if canon(producer.produce(source))!=canon(receipt):raise ValueError('M17_BYTES_MISMATCH_'+name)
    for item in bridge['entries']:
        name=item['case_id']
        if canon(produce_bridge(cases[name]))!=canon(item['bridge']):raise ValueError('M15_BRIDGE_NONDETERMINISTIC')
    print('M17_DETERMINISM: PASS | sources=56 | source_receipts=56 | M15_bridges=9 | canonical_byte_identical=true')

if __name__=='__main__':check()
