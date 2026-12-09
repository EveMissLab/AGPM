"""Produce the immutable 2026-11-18 M25 release inventory (never overwrite parent)."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'M25_DELTA_ONLY'
sys.path[:0]=[str(D/'src'),str(D/'vendor')]
from agpm_m25.independent_checker import GUARDS


def build():
    rows=[]
    for p in sorted(ROOT.rglob('*'),key=lambda x:x.relative_to(ROOT).as_posix()):
        if not p.is_file():continue
        rel=p.relative_to(ROOT).as_posix()
        if rel=='SHA256_MANIFEST.json' or '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        raw=p.read_bytes()
        rows.append({'path':rel,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    obj={'schema':'agpm-m25-conditional-semantic-graph-release-v1',
         'parent_commit':'46144a6bcf695b1b91702a38b354898630812162',
         'scope':'RESTRICTED_M13_M15_M22_M24_TYPED_CONDITIONAL_PROOF_DAG',
         'execution_status':'MODEL_CONTAINER_PRELOCAL_ONLY',
         'guards':GUARDS,'files':rows}
    (ROOT/'SHA256_MANIFEST.json').write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'M25_MANIFEST_BUILT: entries={len(rows)} parent={obj["parent_commit"][:12]}')

if __name__=='__main__':build()
