"""W14 pinned W13 replay gate; requires original parent receipt and rule checker."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w13_checker as v13
from eml_t2a.agpm import moser_w14_checker as v14


def check_parent():
    path=ROOT/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json'
    parent=json.loads(path.read_text('utf8'))
    if parent.get('schema')!='agpm-moser-w13-reference-replay-v1' or v13.sha(parent)!=v14.PARENT_REPLAY_SHA:
        raise RuntimeError('W14 requires the pinned exact W13 parent receipt')
    rows=parent.get('profiles')
    if type(rows) is not list or len(rows)!=2 or [p.get('id') for p in rows]!=[
        'complete_65_piecewise_translation','budget_40_piecewise_prefix']:
        raise RuntimeError('W13 parent profiles missing')
    main=rows[0]['certificate']
    if (v13.sha(main)!=v14.PARENT_MAIN_SHA
        or main['outcome']!='CERTIFIED_W13_PIECEWISE_SE2_FINITE_NET'
        or main['examined_paths']!=1089):
        raise RuntimeError('W13 main parent SHA/outcome invalid')
    for row in rows:
        checked=v13.verify(row['certificate'])
        if not checked.accepted:raise RuntimeError('independent W13 parent checker rejected '+row['id']+': '+checked.detail)
    return main

if __name__=='__main__':
    check_parent();print('PARENT: PASS | W13 pinned SHA and both original profiles independently rechecked')
