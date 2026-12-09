"""CLI producer, fails closed with UNKNOWN but never emits a fake proof."""
import argparse,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'M16_DELTA_ONLY/src'))
from agpm_m16 import producer as p,independent_checker as c
ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--output');args=ap.parse_args()
try:
    src=json.loads(Path(args.source).read_text('utf-8'))
    receipt=p.produce(src)
    if not c.verify(receipt).accepted:raise RuntimeError('INDEPENDENT_CHECKER_REJECTED')
    if args.output:Path(args.output).write_bytes(p.canon(receipt))
    print('M16_CAD: PASS | '+src['source_id']+' | result='+str(receipt['result']['truth']))
except p.Unknown as e:
    print('M16_CAD: UNKNOWN | '+str(e)+' | no proof produced')
    sys.exit(2)
except Exception as e:
    print('M16_CAD: REJECTED | '+str(e))
    sys.exit(1)
