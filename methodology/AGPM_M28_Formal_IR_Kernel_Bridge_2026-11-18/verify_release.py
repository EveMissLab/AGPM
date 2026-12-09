"""Release inventory, strict bytes, canonical Markdown, no claimed kernel pass."""
from __future__ import annotations
import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MANIFEST='SHA256_MANIFEST.json'
def check():
    d=json.loads((ROOT/MANIFEST).read_text(encoding='utf-8'))
    if set(d)!={'schema','parent_commit','execution_status','scope','guards','files'}:raise ValueError('MANIFEST_SCHEMA_KEYS')
    if d['schema']!='agpm-m28-lean-bridge-release-v1' or d['parent_commit']!='ebf6050e23c66a68442abcf76f1f8298049f68d3':raise ValueError('WRONG_PARENT_VERSION')
    if d['execution_status']!='MODEL_CONTAINER_PYTHON_ONLY_LEAN_KERNEL_PENDING' or any(v is not False for v in d['guards'].values()):raise ValueError('UNVERIFIED_KERNEL_PROMOTION')
    actual=sorted((p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()
           and p.name!=MANIFEST and '__pycache__' not in p.parts and '.lake' not in p.parts
           and not p.name.endswith(('.pyc','.pyo'))))
    rows=d['files']
    if type(rows) is not list or len(rows)<40 or [x['path'] for x in rows]!=actual:raise ValueError('BAD_FILE_INVENTORY')
    md=0
    for row in rows:
        if set(row)!={'path','bytes','sha256'}:raise ValueError('ENTRY_SHAPE')
        p=ROOT/row['path'];raw=p.read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('BYTE_DRIFT:'+row['path'])
        if p.suffix in ('.md','.lean','.py','.ps1','.json','.v','.toml','.txt','.yml') or p.name=='lean-toolchain':
            if not row['path'].startswith('M28_DELTA_ONLY/vendor/'):
                if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or not raw.endswith(b'\n'):
                    raise ValueError('UTF8_LF_FORMAT:'+row['path'])
            raw.decode('utf-8')
            if p.suffix=='.md':md+=1
    print(f'M28_RELEASE: PASS | entries={len(rows)} | markdown={md} SHA256=PASS UTF8_LF=PASS PARENT_M27=PINNED LEAN_KERNEL=PENDING ROCQ_KERNEL=PENDING GENERAL_CAD=false')
    return len(rows)
if __name__=='__main__':check()
