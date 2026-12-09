"""M24 deterministic, read-only, fail-closed release validator.

Always compares relative POSIX paths, avoiding Windows/Linux native-case sorting.
"""
from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DELTA=ROOT/'M24_DELTA_ONLY'
MANIFEST=ROOT/'SHA256_MANIFEST.json'
SCHEMA='agpm-m24-typed-semantic-proof-graph-release-v1'
PARENT='8154257dc567b3ca9f8195c2afa4c8a699ec0416'


def checked():
    meta=json.loads(MANIFEST.read_bytes().decode('utf-8'))
    if type(meta) is not dict or set(meta)!={'schema','parent_commit','scope','execution_status','guards','files'}:
        raise ValueError('MANIFEST_SCHEMA_FIELDS')
    if meta['schema']!=SCHEMA or meta['parent_commit']!=PARENT or meta['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY':
        raise ValueError('MANIFEST_SCHEMA_OR_PARENT_OR_STATUS')
    from_path=(DELTA/'references/M23_VERIFIED_PARENT_PIN.json')
    if json.loads(from_path.read_text('utf-8'))['parent_commit']!=PARENT:
        raise ValueError('PARENT_PIN_CHANGED')
    sys.path[:0]=[str(DELTA/'scripts'),str(DELTA/'src'),str(DELTA/'vendor')]
    from agpm_m24.independent_checker import GUARDS
    from agpm_m24.semantics import typed_equal
    if not typed_equal(meta['guards'],GUARDS) or meta['scope']!='RESTRICTED_M22_M23_EXISTENTIAL_SEMANTIC_EMBEDDING_TYPED_DAG':
        raise ValueError('PROOF_SCOPE_CHANGED')
    rows=meta['files']
    if type(rows) is not list or len(rows)<50:raise ValueError('SHORT_OR_INVALID_MANIFEST')
    files=[]
    for path in sorted(ROOT.rglob('*'),key=lambda p:p.relative_to(ROOT).as_posix()):
        if not path.is_file():continue
        rel=path.relative_to(ROOT).as_posix()
        if '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')) or rel=='SHA256_MANIFEST.json':continue
        files.append(rel)
    if [row['path'] for row in rows]!=files or len(set(files))!=len(files):
        raise ValueError('FILE_INVENTORY_OR_CANONICAL_ORDER_CHANGED')
    text_files=0
    for row in rows:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:raise ValueError('WRONG_MANIFEST_ROW')
        name=row['path'];raw=(ROOT/name).read_bytes()
        if type(row['bytes']) is not int or type(row['sha256']) is not str or row['bytes']!=len(raw) or row['sha256']!=hashlib.sha256(raw).hexdigest():
            raise ValueError('SHA256_OR_BYTE_LENGTH_MISMATCH:'+name)
        if Path(name).suffix in ('.md','.json','.py','.ps1','.txt'):
            inherited_empty_init=(not raw and name.startswith('M24_DELTA_ONLY/vendor/') and name.endswith('/__init__.py'))
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or (not raw.endswith(b'\n') and not inherited_empty_init):
                raise ValueError('UTF8_OR_LF_POLICY:'+name)
            raw.decode('utf-8',errors='strict');text_files+=1
    sys.path[:0]=[str(DELTA/'scripts'),str(DELTA/'src'),str(DELTA/'vendor')]
    from validate_canonical_math import check
    md=sorted(ROOT.rglob('*.md'),key=lambda p:p.relative_to(ROOT).as_posix())
    for p in md:check(p)
    return len(rows),text_files,len(md)

if __name__=='__main__':
    n,nt,nm=checked()
    print(f'M24_RELEASE: PASS | entries={n} text={nt} markdown={nm} UTF8_CANONICAL_MATH=PASS SHA256=PASS M23_PARENT_PIN=PASS RH=false GRH=false BSD=false LEAN=false GENERAL_CAD=false')
