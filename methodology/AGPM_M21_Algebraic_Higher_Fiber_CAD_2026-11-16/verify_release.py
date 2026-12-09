"""Validate canonical UTF-8/LF source, SHA256 and exact M21 release inventory."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
MANIFEST='SHA256_MANIFEST.json'

def verify():
    d=json.loads((ROOT/MANIFEST).read_text(encoding='utf-8'))
    if set(d)!= {'schema','parent_commit','scope','files','execution_status','rh_proved','grh_proved','bsd_proved','lean_coq_checked','general_cad'}:
        raise ValueError('RELEASE_SCHEMA')
    if d['schema']!='agpm-m21-quadratic-algebraic-base-release-v1' or d['parent_commit']!='0114f9eb0c19f9a332abdef1fe053c4a4c042740' or len(d['files'])<50:
        raise ValueError('MANIFEST_POLICY_CHANGED')
    if any(d[k] is not False for k in ('rh_proved','grh_proved','bsd_proved','lean_coq_checked','general_cad')):
        raise ValueError('PROOF_SCOPE_PROMOTION')
    expected=[]
    for p in sorted(ROOT.rglob('*'), key=lambda p: p.as_posix()):
        if not p.is_file():continue
        rel=p.relative_to(ROOT).as_posix()
        if '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        if rel==MANIFEST:continue
        expected.append(rel)
    rows=d['files'];paths=[z['path'] for z in rows]
    if paths!=sorted(paths) or len(paths)!=len(set(paths)) or paths!=expected:
        raise ValueError('FILE_INVENTORY_MISMATCH')
    canonical_count=0
    for z in rows:
        if type(z) is not dict or set(z)!={'path','bytes','sha256'}:raise ValueError('BAD_ROW_SHAPE')
        path=z['path']
        if type(path) is not str or '\\' in path or not path or path.startswith('/') or '..' in Path(path).parts:raise ValueError('PATH_ESCAPE')
        raw=(ROOT/path).read_bytes()
        if len(raw)!=z['bytes'] or hashlib.sha256(raw).hexdigest()!=z['sha256']:raise ValueError('FILE_HASH_MISMATCH: '+path)
        if path.endswith(('.md','.py','.ps1','.json','.txt')):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or (raw and not raw.endswith(b'\n')):raise ValueError('CANONICAL_UTF8_LF: '+path)
            s=raw.decode('utf-8')
            if path.endswith('.md'):
                if any(k in s for k in (r'\(',r'\)',r'\[',r'\]')):
                    raise ValueError('NONCANONICAL_MATH_DELIMITER: '+path)
                canonical_count+=1
    return len(rows),canonical_count
if __name__=='__main__':
    n,m=verify()
    print(f'M21_RELEASE: PASS | entries={n} | markdown={m} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M20_PIN=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
