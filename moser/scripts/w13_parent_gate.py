"""Strict and local-only W12 parent receipt gate, no GitHub/network operations."""
from __future__ import annotations
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PARENT='06f18183048aa27974efa341934897725568f46540b0bb87fc2902e28d5a7b0d'
PARENT_MAIN='07686d03a0e3d2e1aeab467e91bcbeb84a4c63d4b873372a4641fb7e42cace25'

def digest(v):
    return hashlib.sha256((json.dumps(v,ensure_ascii=False,sort_keys=True,
                separators=(',',':'),allow_nan=False)+'\n').encode('utf8')).hexdigest()

def check_parent():
    from eml_t2a.agpm.moser_w12_checker import verify as verify12
    path=ROOT/'evidence'/'AGPM_MOSER_W12_REFERENCE_REPLAY.json'
    if not path.is_file():raise RuntimeError('W13 missing W12 genuine parent receipt')
    parent=json.loads(path.read_text(encoding='utf8'))
    if (type(parent) is not dict or parent.get('schema')!='agpm-moser-w12-reference-replay-v1'
        or digest(parent)!=PARENT):
        raise RuntimeError('W13 pinned W12 parent SHA/schema mismatch')
    rows=parent.get('profiles')
    if (type(rows) is not list or len(rows)!=2 or
        [r.get('id') for r in rows]!=['complete_affine_translation','budget_40_affine_translation']):
        raise RuntimeError('W13 ancestor W12 profiles changed')
    for row in rows:
        if not verify12(row['certificate']).accepted:
            raise RuntimeError('W13 W12 parent independent checker rejected profile')
    main=rows[0]['certificate']
    if (digest(main)!=PARENT_MAIN or main.get('examined_paths')!=1089 or
        main.get('outcome')!='CERTIFIED_W12_AFFINE_CAYLEY_FINITE_NET' or
        main.get('new_area_exact')!='109989287425132806388766969/28134997093449142307389440'):
        raise RuntimeError('W13 W12 full ancestor certificate changed')
    return True

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT/'src'))
    check_parent()
    print('PARENT: PASS | genuine pinned W12 receipt / complete parent reverified')
