"""Fail-closed AGPM-M27 byte-level release validation, no Git writes."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DELTA=ROOT/'M27_DELTA_ONLY'
sys.path[0:0]=[str(DELTA/'src'),str(DELTA/'vendor'),str(DELTA/'scripts')]
from agpm_m27.independent_checker import GUARDS,PARENT,TRUST_EPOCH,trusted_epoch
from agpm_m24.semantics import typed_equal
from verify_parent import check as check_parent
from validate_canonical_math import check as check_math


def checked():
    m=json.loads((ROOT/'SHA256_MANIFEST.json').read_text('utf8'))
    if type(m) is not dict or set(m)!={'schema','parent_commit','scope','trust_epoch','execution_status','guards','files'}:
        raise ValueError('M27_MANIFEST_FIELDS_CHANGED')
    if (m['schema']!='agpm-m27-incremental-proof-recertification-release-v1' or m['parent_commit']!=PARENT
        or m['scope']!='PINNED_M26_BASELINE_FULL_REPLAY_INCREMENTAL_AFTER_TYPED_DAG'
        or m['trust_epoch']!=TRUST_EPOCH or m['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY'
        or not typed_equal(m['guards'],GUARDS)):
        raise ValueError('M27_RELEASE_POLICY_OR_HISTORY_PROMOTION')
    if check_parent()!=39 or trusted_epoch()!=TRUST_EPOCH:
        raise ValueError('M26_PARENT_TRUST_PIN_MISMATCH')
    files=[]
    for path in sorted(ROOT.rglob('*'),key=lambda p:p.relative_to(ROOT).as_posix()):
        if not path.is_file():continue
        rel=path.relative_to(ROOT).as_posix()
        if rel=='SHA256_MANIFEST.json' or '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        files.append(rel)
    entries=m['files']
    if type(entries) is not list or len(entries)<85 or [x['path'] for x in entries]!=files or len(files)!=len(set(files)):
        raise ValueError('M27_RELEASE_INVENTORY_MISMATCH')
    text_count=0
    for row in entries:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:
            raise ValueError('M27_MANIFEST_BAD_ENTRY')
        data=(ROOT/row['path']).read_bytes()
        if type(row['bytes']) is not int or type(row['sha256']) is not str or len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
            raise ValueError('M27_RELEASE_TAMPERED:'+row['path'])
        if Path(row['path']).suffix.lower() in ('.md','.py','.json','.ps1','.txt'):
            data.decode('utf8','strict')
            if data.startswith(b'\xef\xbb\xbf') or b'\r' in data or (data and not data.endswith(b'\n')):
                raise ValueError('M27_NONCANONICAL_UTF8_TEXT:'+row['path'])
            text_count+=1
    markdown=sorted(ROOT.rglob('*.md'),key=lambda p:p.relative_to(ROOT).as_posix())
    for p in markdown:check_math(p)
    _paper=DELTA/'paper/AGPM_M27_增量證明維護依賴差分與跨版本證書再認證_正式UTF8.md'
    if _paper.is_file() and _paper.stat().st_size<15000:  # public edition: paper withheld (PUBLIC_EDITION.md)
        raise ValueError('M27_INCOMPLETE_CANONICAL_PAPER')
    return len(entries),text_count,len(markdown)
if __name__=='__main__':
    a,b,c=checked()
    print(f'M27_RELEASE: PASS | entries={a} text={b} markdown={c} UTF8_CANONICAL_MATH=PASS SHA256=PASS '
          'M26_PARENT_PIN=PASS RH=false GRH=false BSD=false LEAN=false GENERAL_CAD=false PERSISTENT_CACHE=false')
