"""Issue W2 robust-family certificate then verify it before any evidence output."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from eml_t2a.agpm.moser_w2_prover import issue
from eml_t2a.agpm.moser_w2_checker import verify

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=R/'examples/agpm_moser_w2_robust_tubes.json')
    ap.add_argument('--output',type=Path,default=R/'evidence/AGPM_MOSER_W2_REFERENCE_REPLAY.json')
    args=ap.parse_args()
    obj=json.loads(args.source.read_text(encoding='utf-8'))
    receipt=issue(obj)
    verdict=verify(receipt)
    if not verdict.accepted:raise RuntimeError('W2 checker rejected: '+verdict.detail)
    dump=json.dumps(receipt,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(dump,encoding='utf-8')
    print('RESULT: PASS | '+verdict.verdict+' | '+verdict.detail)
    print('ORIENTATION: reversing_cells='+str(receipt['orientation_reversing_cell_count'])+
          ' | all_SE2='+str(receipt['all_placements_in_SE2']))
    print('RECEIPT_SHA256: '+hashlib.sha256(dump.encode('utf-8')).hexdigest())
if __name__=='__main__':main()
