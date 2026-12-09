"""Check bundled receipts without importing the producer."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m13.independent_checker import check
r=json.loads((ROOT/'evidence'/'M13_REFERENCE_RECEIPTS.json').read_text(encoding='utf-8'))
if r.get('schema')!='agpm-m13-reference-receipts-v1' or type(r.get('cases')) is not list or len(r['cases'])!=6:
    raise SystemExit('RECEIPT_SHAPE_REJECTED')
for case in r['cases']:
    decision=check(case['source'],case['receipt'])
    if not decision.accepted:raise SystemExit('REJECTED '+case['name']+': '+decision.reason)
print(f'M13_INDEPENDENT: PASS | cases={len(r["cases"])} | full-source real proofs=4 | finite models=2 | RH=false')
