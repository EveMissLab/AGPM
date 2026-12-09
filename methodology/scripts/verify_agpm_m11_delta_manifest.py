"""Check M11 additive files against fixed SHA-256 list, no network access."""
from pathlib import Path
import hashlib, json
ROOT=Path(__file__).resolve().parents[1]
def check():
    m=json.loads((ROOT/'SHA256_MANIFEST_M11_DELTA.json').read_text(encoding='utf-8'))
    if m.get('schema')!='agpm-m11-additive-sha256-v1':raise ValueError('unexpected manifest schema')
    rows=m['files']
    if type(rows) is not list or len(rows)!=14:raise ValueError('M11 payload count mismatch')
    paths=set()
    for item in rows:
        name=item['path']
        if not name or name.startswith('/') or '..' in Path(name).parts or name in paths:raise ValueError('unsafe path')
        paths.add(name)
        actual=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        if actual!=item['sha256']:raise ValueError(f'M11 file changed: {name}')
    print(f'AGPM M11 DELTA SHA256 PASSED: {len(rows)} / {len(rows)}')
if __name__=='__main__':check()
