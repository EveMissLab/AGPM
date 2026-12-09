from pathlib import Path
import json,sys,hashlib
R=Path(__file__).resolve().parents[2];D=R/'M15_DELTA_ONLY';sys.path.insert(0,str(D/'src'))
from agpm_m15.adapter_checker import verify_bridge
snap=json.loads((D/'references'/'M14_SOURCE_SNAPSHOTS.json').read_text('utf-8'))
receipt=json.loads((D/'evidence'/'M15_M14_ADAPTER_RECEIPTS.json').read_text('utf-8'))
if snap['schema']!='agpm-m15-m14-source-snapshots-v1' or receipt['schema']!='agpm-m15-m14-adapter-suite-v1':raise SystemExit('M15_M14_SCHEMA')
if len(snap['records'])!=8 or len(receipt['records'])!=8:raise SystemExit('M15_M14_COUNT')
for s,b in zip(snap['records'],receipt['records']):
    if b['m14_source']!=s['m14_original_source']:raise SystemExit('M15_M14_SOURCE_NOT_PINNED')
    result=verify_bridge(b)
    if not result.accepted:raise SystemExit('M15_M14_BAD_BRIDGE '+result.detail)
print('M15_M14_ADAPTER: PASS | 8/8 M14 dimension-one semantic bindings independently checked')
