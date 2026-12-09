"""Independent W2 receipt replay; does not import the W2 producer."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from eml_t2a.agpm.moser_w2_checker import verify

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=R/'examples/agpm_moser_w2_robust_tubes.json')
    ap.add_argument('--receipt',type=Path,default=R/'evidence/AGPM_MOSER_W2_REFERENCE_REPLAY.json')
    args=ap.parse_args()
    data=args.receipt.read_bytes()
    cert=json.loads(data.decode('utf-8',errors='strict'))
    source=json.loads(args.source.read_text(encoding='utf-8'))
    if cert.get('source')!=source:
        print('RESULT: FAIL | receipt source mismatch',file=sys.stderr)
        raise SystemExit(2)
    decision=verify(cert)
    print('RESULT: '+('PASS' if decision.accepted else 'FAIL')+' | '+decision.verdict+' | '+decision.detail)
    print('RECEIPT_SHA256: '+hashlib.sha256(data).hexdigest())
    if not decision.accepted:raise SystemExit(2)
if __name__=='__main__':main()
