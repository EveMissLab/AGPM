"""Read-only canonical replay of M14 fixture data and producer serialization."""
from pathlib import Path
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[2]
DELTA=ROOT/'M14_DELTA_ONLY'
sys.path.insert(0,str(DELTA/'src'))
from agpm_m14 import producer
from agpm_m14.independent_checker import check


def run():
    index=json.loads((DELTA/'evidence'/'M14_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    seen=[]
    for row in index['cases']:
        p=DELTA/row['file']
        raw=p.read_bytes()
        data=json.loads(raw)
        if producer.canonical(data)!=raw:raise ValueError('FIXTURE_CANONICAL_BYTES')
        new=producer.make(data['source'],data['receipt']['mode'],data['receipt']['proof'])
        if producer.canonical(new)!=producer.canonical(data['receipt']):raise ValueError('REGENERATED_RECEIPT_DIFFERS')
        if not check(data['source'],new).accepted:raise ValueError('CHECK_FAILED')
        if hashlib.sha256(raw).hexdigest()!=row['file_sha256']:raise ValueError('HASH_CHANGED')
        seen.append(p.name)
    if len(seen)!=12:raise ValueError('EXPECTED_12')
    print('M14_DETERMINISM: PASS | byte-identical=true | sources=12 | receipts=12')
if __name__=='__main__':run()
