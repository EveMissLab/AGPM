"""Rebuild deterministic evidence from original fixtures, without writing files."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m13.producer import make_receipt,canonical
from agpm_m13.independent_checker import check
f=ROOT/'evidence'/'M13_REFERENCE_RECEIPTS.json'
d=json.loads(f.read_text('utf-8'))
if type(d) is not dict or set(d)!={'schema','cases'} or d['schema']!='agpm-m13-reference-receipts-v1':
    raise SystemExit('BAD_REFERENCE_SCHEMA')
if len(d['cases'])!=6:raise SystemExit('WRONG_REFERENCE_COUNT')
rebuilt=[]
for rec in d['cases']:
    name=rec['name']
    s=json.loads((ROOT/'fixtures'/f'{name}.json').read_text('utf-8'))
    if s!=rec['source']:raise SystemExit('SOURCE_FILE_CONTENT_MISMATCH')
    r=make_receipt(s,rec['receipt']['mode'],
                   None if rec['receipt']['mode']=='FINITE_AUDIT' else rec['receipt']['proof'])
    if not check(s,r).accepted:raise SystemExit('M13_INDEPENDENT_REFUSED')
    rebuilt.append({'name':name,'source':s,'receipt':r})
if canonical({'schema':'agpm-m13-reference-receipts-v1','cases':rebuilt})!=f.read_bytes():
    raise SystemExit('CANONICAL_EVIDENCE_NOT_BIT_IDENTICAL')
print('M13_REPLAY: PASS | source files=6 | receipts=6 | byte-identical=true')
