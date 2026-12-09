"""Windows original W15 angle-use verification + W16/W17 proof and Git gates.

W18's stand-alone receipt has CONDITIONAL status until THIS original source
gate succeeds against the real Windows worktree and its original Git history.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from eml_t2a.agpm.moser_w16_checker import digest
from w17_parent_gate import run as run_original_w15_w16_gate
from verify_agpm_moser_w17 import run as verify_w17_original

P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P17='90aaf5455a731c60a391423985798e7cef21ed9ac49968cc8bc76091e71e1632'
EXPECTED={0:['-7/16384','1/16384',1],8:['16377/16384','1/16384',1],
          16:['-12295/16384','1/16384',1],24:['12281/16384','1/16384',1]}
FULL={'0':495,'8':170,'16':6,'24':6}
PREFIX={'0':33,'8':6,'16':1}
COMMIT='ab0c62366e88c09077f63ebb8f509d0b345c2564'  # exact upstream Git commit


def check_selected_cells(w15,w16):
    """Pure original-W15 selected-cell obligation; checked AFTER W15 full replay."""
    if w15['schema']!='agpm-moser-w15-reference-replay-v1' or len(w15['profiles'])!=2:
        raise RuntimeError('not the original complete W15 replay')
    full=w15['profiles'][0]['certificate'];budget=w15['profiles'][1]['certificate']
    if (full['examined_retained_paths']!=677 or not full['retained_dictionary_exhausted'] or
        budget['examined_retained_paths']!=40 or budget['retained_dictionary_exhausted'] or
        len(full['placements'])!=677 or len(budget['placements'])!=40):
        raise RuntimeError('W15 original quantifier status is not suitable')
    if full['retained_indices']!=w16['profiles'][0]['certificate']['retained_indices']:
        raise RuntimeError('W15 original path universe differs from W16 source classification')
    for key,cell in EXPECTED.items():
        if full['angle_cells'][key]!=cell or budget['angle_cells'][key]!=cell:
            raise RuntimeError('W15 original Cayley cell drifted')
    for rows,expected in ((full['placements'],FULL),(budget['placements'],PREFIX)):
        hist={str(k):v for k,v in Counter(row['angle_cell_index'] for row in rows).items()}
        if hist!=expected or set(int(k) for k in hist)!=set(int(k) for k in expected):
            raise RuntimeError('W15 original angle selection not fully inside four declared cells')
        if any(row['path_index']!=full['retained_indices'][i] for i,row in enumerate(rows)):
            raise RuntimeError('W15 original path-to-angle mapping drifted')
    if any(budget['placements'][i]['angle_cell_index']!=full['placements'][i]['angle_cell_index']
           for i in range(40)):
        raise RuntimeError('W15 budget angles are not a prefix of original full angles')
    return True


def check():
    w15,w16=run_original_w15_w16_gate()
    if digest(w15)!=P15:
        raise RuntimeError('W15 original receipt fingerprint changed')
    check_selected_cells(w15,w16)
    w17=verify_w17_original(repo_root=str(ROOT))
    if digest(w17)!=P17:
        raise RuntimeError('W17 original digest mismatch')
    if subprocess.run(['git','-C',str(ROOT),'merge-base','--is-ancestor',COMMIT,'HEAD'],
                      check=False,capture_output=True).returncode!=0:
        raise RuntimeError('W17 accepted Git commit not an ancestor of this worktree')
    print('PARENT: PASS | original W15 677+40 angle histograms + W16 source + W17 original receipt and Git ancestry')
    return w15,w16,w17

if __name__=='__main__': check()
