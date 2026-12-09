"""Offline receipt replay; does not execute the producer."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from eml_t2a.agpm.moser_w0_checker import verify


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("receipt",type=Path,nargs="?",default=ROOT/"evidence/AGPM_MOSER_W0_REFERENCE_REPLAY.json")
    args=parser.parse_args()
    cert=json.loads(args.receipt.read_text(encoding="utf-8"))
    verdict=verify(cert)
    print("RESULT: "+("PASS" if verdict.accepted else "FAIL")+" | "+verdict.verdict+" | "+verdict.detail)
    if not verdict.accepted: raise SystemExit(2)

if __name__=="__main__":main()
