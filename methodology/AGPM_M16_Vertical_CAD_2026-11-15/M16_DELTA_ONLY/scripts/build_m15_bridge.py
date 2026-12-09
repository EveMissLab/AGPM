"""Build fixtures from original M15 producer; not an independent validator."""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[2];delta=root/'M16_DELTA_ONLY'
sys.path.insert(0,str(delta/'src'))
from agpm_m16 import producer as m16, m15_adapter
m15_dir=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15/M15_DELTA_ONLY/src')
if not (m15_dir/'agpm_m15/producer.py').is_file():raise SystemExit('M15_PRODUCER_NOT_PRESENT')
sys.path.insert(0,str(m15_dir))
from agpm_m15 import producer as m15
from agpm_m15 import independent_checker as m15check
ids=('X2_PLUS_1_NEGATIVE','X2_PLUS_1_POSITIVE','OPEN_X_EXCLUDES_ZERO','CLOSED_X_INCLUDES_ZERO','NEGATIVE_SQUARE_EMPTY','ZERO_ALWAYS_TRUE','ZERO_ALWAYS_FALSE','X_SPLIT_HALF_LINE','X_SPLIT_NARROW')
rows=[]
for name in ids:
    a=json.loads((delta/'fixtures'/(name.lower()+'.json')).read_text('utf-8'))
    old=m15_adapter.translate(a)
    old_cert=m15.produce(old)
    new_cert=m16.produce(a)
    assert m15check.verify(old_cert).accepted
    assert new_cert['result']['truth'] is old_cert['result']['truth']
    rows.append({'source_id':name,'m16_receipt':new_cert,'m15_receipt':old_cert})
(delta/'evidence/M16_M15_BRIDGE_RECEIPTS.json').write_bytes(m16.canon({'schema':'agpm-m16-m15-reduction-v1','records':rows}))
print('M16_M15_BRIDGE_PRODUCED | rows='+str(len(rows)))
