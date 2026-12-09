"""Windows original W15-W18 ancestry and selected-angle provenance gate.

Requires actual Git checkout and original W15 motion receipt. This gate must
pass BEFORE calling a W19 receipt a fully-origin-validated advisory atlas.
"""
from __future__ import annotations
from pathlib import Path
import sys,subprocess,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from w18_parent_gate import check as original_w18_gate
from verify_agpm_moser_w18 import run as verify_original_w18
from eml_t2a.agpm.moser_w16_checker import digest

P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P18='17b860511a18ae45370631fa04d7f45adb00b7cb43056ea28f6aa0883f65c62d'
MAP_SHA='492ae6765fd84a87b58c6111fc94c7510878a8046fae2d67054c7c7e7b4f30da'
C18='90aced9c71914817b7351371acfb03312d590c5c'


def run():
    w15,w16,_=original_w18_gate() # independently checks original W15/16/17 + commit ancestry
    if digest(w15)!=P15:raise RuntimeError('W15 original receipt hash differs')
    motion=w15['profiles'][0]['certificate']['placements']
    budget=w15['profiles'][1]['certificate']['placements']
    if len(motion)!=677 or len(budget)!=40 or [x['path_index'] for x in motion]!=w16['profiles'][0]['certificate']['retained_indices']:
        raise RuntimeError('W15/W16 motion order mismatch')
    record=bytes(x['angle_cell_index'] for x in motion)
    if hashlib.sha256(record).hexdigest()!=MAP_SHA:
        raise RuntimeError('original W15 path-to-angle selection has changed')
    if [p['angle_cell_index'] for p in budget]!=[p['angle_cell_index'] for p in motion[:40]]:
        raise RuntimeError('W15 full/prefix source selection differs')
    r18=verify_original_w18(repo_root=str(ROOT))
    if digest(r18)!=P18:raise RuntimeError('original W18 receipt changed')
    if subprocess.run(['git','-C',str(ROOT),'merge-base','--is-ancestor',C18,'HEAD'],
                      capture_output=True,check=False).returncode!=0:
        raise RuntimeError('W18 confirmed upstream commit not an ancestor')
    print('PARENT: PASS | original W15 677 paths to 4 cells independently verified + W16/W17/W18 receipts + Git ancestry')
    return w15,w16,r18

if __name__=='__main__':run()
