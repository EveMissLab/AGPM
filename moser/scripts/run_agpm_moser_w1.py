"""Offline W1 certificate producer; verifies output before writing to evidence."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from eml_t2a.agpm.moser_w1_prover import issue
from eml_t2a.agpm.moser_w1_checker import verify

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=R/'examples/agpm_moser_w1_affine_families.json')
    ap.add_argument('--output',type=Path,default=R/'evidence/AGPM_MOSER_W1_REFERENCE_REPLAY.json')
    args=ap.parse_args()
    source=json.loads(args.source.read_text(encoding='utf-8'))
    receipt=issue(source)
    checked=verify(receipt)
    if not checked.accepted:raise RuntimeError('independent W1 checker rejected: '+checked.detail)
    text=json.dumps(receipt,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(text,encoding='utf-8')
    print('RESULT: PASS | '+checked.verdict+' | '+checked.detail)
    print('RECEIPT_SHA256: '+hashlib.sha256(text.encode('utf-8')).hexdigest())

if __name__=='__main__':main()
