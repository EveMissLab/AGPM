"""Explicit read-only cross-check of 9 y-independent sources with original M15.

Run against the actual Git worktree after verify_parent.py has passed.
"""
import argparse,importlib,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[2];delta=root/'M16_DELTA_ONLY'
sys.path.insert(0,str(delta/'src'))
from agpm_m16 import m15_bridge_checker
from verify_parent import verify as parent_check

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root',required=True)
    args=parser.parse_args()
    parent_check(args.repo_root)
    m15src=Path(args.repo_root)/'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15/M15_DELTA_ONLY/src'
    sys.path.insert(0,str(m15src))
    original=importlib.import_module('agpm_m15.independent_checker')
    rows=json.loads((delta/'evidence/M16_M15_BRIDGE_RECEIPTS.json').read_text('utf-8'))
    n=m15_bridge_checker.check(rows,original)
    print(f'M16_M15_BRIDGE: PASS | {n}/{n} original M15 and M16 independently accepted | semantic_truth_agrees=true')
