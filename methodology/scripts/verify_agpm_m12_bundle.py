"""Independent offline replay verifier for 37 M12 reference cases."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.m12_checker import verify_m12_receipt

def verify(path=None):
    f=Path(path) if path else ROOT/'evidence/AGPM_M12_REFERENCE_REPLAY.json'
    doc=json.loads(f.read_text(encoding='utf-8'))
    if type(doc) is not dict or set(doc)!={'schema','date','scope','rh_claim','machine_proof_claim','measured_speedup_claim','cases'} or \
       doc['schema']!='agpm-m12-deterministic-cross-strategy-replay-v1' or \
       doc['scope']!='RATIONAL_AFFINE_BOUNDED_COST_AUDIT_NO_RH' or \
       doc['rh_claim'] is not False or doc['machine_proof_claim'] is not False or \
       doc['measured_speedup_claim'] is not False:
        raise ValueError('M12 replay claims or schema invalid')
    rows=doc['cases']
    if type(rows) is not list or len(rows)!=37:raise ValueError('unexpected fixed replay cases')
    names=set();count=0
    for item in rows:
        if type(item) is not dict or set(item)!={'id','receipt','expected_verdict'}:
            raise ValueError('bad case shape')
        label=item['id']
        if type(label) is not str or not label or label in names:raise ValueError('case ids duplicated')
        names.add(label)
        result=verify_m12_receipt(item['receipt'])
        if not result.accepted or result.verdict!=item['expected_verdict']:
            raise ValueError('independent M12 cost audit failed for '+label+': '+repr(result))
        count+=1
    print(f'ALL M12 OFFLINE RECEIPTS VERIFIED: {count} / {len(rows)}; exact bounded proxy only; no runtime claim')
    return count
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
