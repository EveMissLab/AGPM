"""Offline independent receipt replay. Does not import the W1 producer."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from eml_t2a.agpm.moser_w1_checker import verify

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--receipt',type=Path,default=R/'evidence/AGPM_MOSER_W1_REFERENCE_REPLAY.json')
    ap.add_argument('--source',type=Path,default=R/'examples/agpm_moser_w1_affine_families.json')
    args=ap.parse_args()
    cert=json.loads(args.receipt.read_text(encoding='utf-8'))
    source=json.loads(args.source.read_text(encoding='utf-8'))
    if cert.get('source')!=source:
        print('RESULT: FAIL | receipt source differs from canonical sample',file=sys.stderr)
        raise SystemExit(2)
    verdict=verify(cert)
    print('RESULT: '+('PASS' if verdict.accepted else 'FAIL')+' | '+verdict.verdict+' | '+verdict.detail)
    if not verdict.accepted: raise SystemExit(2)

if __name__=='__main__':main()
