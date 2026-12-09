"""Real W16→W15 chain gate; requires installed original receipts and Git history.

This is deliberately not embedded in W17's lightweight producer/checker.
"""
from __future__ import annotations
from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from eml_t2a.agpm.moser_w16_checker import digest
from w16_parent_gate import parent_gate as verify_w15_original
from verify_agpm_moser_w16 import run as verify_w16_original

P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
C16='e0037d5813285ec48d8a7848bd0d2bd17a0c6512'


def run():
    # Original W15's 677 full-curve motion certificates, W14 and Git W15 ancestry.
    w15=verify_w15_original()
    if digest(w15)!=P15:
        raise RuntimeError('W15 cryptographic original after gate changed')
    # W16's 677 constructive source lifts, 412 excluded, 2 independently replayed profiles.
    w16=verify_w16_original()
    if digest(w16)!=P16:
        raise RuntimeError('W16 original proof changed')
    cert=w16['profiles'][0]['certificate']
    if cert.get('source_classification_complete') is not True or cert.get('closed_liftable_total')!=677:
        raise RuntimeError('W16 parent not a complete closed-source classification')
    if subprocess.run(['git','-C',str(ROOT),'merge-base','--is-ancestor',C16,'HEAD'],
                      check=False,capture_output=True).returncode!=0:
        raise RuntimeError('W16 expected original commit is not an ancestor')
    print('PARENT: PASS | W15 original full placement replay + W16 closed source complete replay + W16 commit ancestry')
    return w15,w16

if __name__=='__main__':run()
