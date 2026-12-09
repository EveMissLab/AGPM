from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[2];D=R/'M15_DELTA_ONLY';sys.path.insert(0,str(D/'src'))
from agpm_m15.producer import produce,canon
from agpm_m15.adapter_m14 import produce_bridge
refs=json.loads((D/'evidence'/'M15_REFERENCE_RECEIPTS.json').read_text('utf-8'))
for r in refs['receipts']:
    if canon(produce(r['source']))!=canon(r):raise SystemExit('M15_NONDETERMINISTIC_SOURCE')
adapters=json.loads((D/'evidence'/'M15_M14_ADAPTER_RECEIPTS.json').read_text('utf-8'))
for b in adapters['records']:
    if canon(produce_bridge(b['m14_source']))!=canon(b):raise SystemExit('M15_NONDETERMINISTIC_ADAPTER')
print('M15_DETERMINISM: PASS | 30 source receipts + 8 M14 adapter receipts | canonical bytes exact')
