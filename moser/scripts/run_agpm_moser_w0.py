"""AGPM x Moser W0: generate and independently verify finite-placement receipt."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from eml_t2a.agpm import moser_w0_core as g
from eml_t2a.agpm.moser_w0_prover import issue
from eml_t2a.agpm.moser_w0_checker import verify


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",type=Path,default=ROOT/"examples/agpm_moser_w0_sample.json")
    parser.add_argument("--out",type=Path,default=ROOT/"evidence/AGPM_MOSER_W0_REFERENCE_REPLAY.json")
    args=parser.parse_args()
    source=json.loads(args.input.read_text(encoding="utf-8"))
    certificate=issue(source)
    check=verify(certificate)
    if not check.accepted:
        raise SystemExit("FAIL: Moser W0 independent check: "+check.detail)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_bytes(g.canonical_bytes(certificate))
    print("RESULT: PASS | "+check.verdict+" | "+check.detail)
    print("SHA256 receipt: "+g.digest(certificate))
    print("WROTE: "+str(args.out))

if __name__=="__main__": main()
