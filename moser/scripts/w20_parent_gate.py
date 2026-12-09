"""Native Windows mandatory W15-W19 provenance and Git ancestor gate.

No new Git changes. Runs ORIGINAL parent sources, not copied model snapshots.
"""
from __future__ import annotations
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from w19_parent_gate import run as parent_gate_w19
from verify_agpm_moser_w19 import run as verify_original_w19
from eml_t2a.agpm.moser_w20_checker import digest,P19,P16,P19_MAIN

C19='89c52f8'  # W19 locally accepted and remotely pushed parent commit.

def run():
    w15,w16,w18=parent_gate_w19()
    receipt=verify_original_w19(repo_root=str(ROOT))
    if digest(receipt)!=P19 or digest(w16)!=P16:
        raise RuntimeError('W19 or W16 reference replay differs from pinned W20 source')
    if digest(receipt['profiles'][0]['certificate'])!=P19_MAIN:
        raise RuntimeError('W19 complete original atlas is not the W20 parent')
    ancestor=subprocess.run(['git','-C',str(ROOT),'merge-base','--is-ancestor',C19,'HEAD'],
                 capture_output=True,check=False)
    if ancestor.returncode!=0:raise RuntimeError('W19 Git parent not ancestor of W20 checkout')
    current=ROOT/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json'
    if hashlib.sha256(current.read_bytes()).hexdigest()!=P19:
        raise RuntimeError('W19 original raw receipt SHA-256 not pinned')
    print('PARENT: PASS | original W15/W16/W17/W18 + verified W19 full atlas + W19 Git ancestry')
    return receipt

if __name__=='__main__':run()
