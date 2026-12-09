"""Verify the entire M22 release with cross-platform POSIX-relative path order."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'

def run():
    b=MANIFEST.read_bytes()
    if b.startswith(b'\xef\xbb\xbf') or b'\r' in b:raise ValueError('MANIFEST_NOT_UTF8_LF')
    d=json.loads(b.decode('utf-8'))
    if d['schema']!='agpm-m22-validated-additive-release-v1' or d['parent_commit']!='1342e2f8bd64ec1204bda515d2141c411507e712':
        raise ValueError('BAD_RELEASE_PARENT')
    if any(d[k] is not False for k in ('rh_proved','grh_proved','bsd_proved','lean_coq_checked','general_cad')):
        raise ValueError('FORBIDDEN_PROOF_PROMOTION')
    rows=d['files']
    if type(rows) is not list or len(rows)<50:raise ValueError('INCOMPLETE_RELEASE')
    listing=sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()
                   and p.name!='SHA256_MANIFEST.json' and '__pycache__' not in p.parts
                   and not p.name.endswith(('.pyc','.pyo','.DS_Store')))
    paths=[z['path'] for z in rows]
    if paths!=listing or paths!=sorted(paths) or len(paths)!=len(set(paths)):
        raise ValueError('RELEASE_INVENTORY_MISMATCH')
    md=0
    for z in rows:
        if type(z) is not dict or set(z)!={'path','bytes','sha256'}:raise ValueError('BAD_FILE_MANIFEST_ROW')
        path=z['path'];p=ROOT/path
        if path.startswith('/') or '..' in Path(path).parts or '\\' in path:raise ValueError('UNSAFE_MANIFEST_PATH')
        raw=p.read_bytes()
        if len(raw)!=z['bytes'] or hashlib.sha256(raw).hexdigest()!=z['sha256']:
            raise ValueError('CHANGED_FILE: '+path)
        if path.endswith(('.md','.py','.ps1','.json','.txt')):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('UTF8_BOM_OR_CRLF: '+path)
            text=raw.decode('utf-8')
            if path.endswith('.md'):
                md+=1
                if not text.endswith('\n'):raise ValueError('NO_FINAL_NEWLINE: '+path)
                if re.search(r'\\(?:\[|\]|\(|\))',text):
                    raise ValueError('NONCANONICAL_MATH_DELIMITER: '+path)
    print(f'M22_RELEASE: PASS | entries={len(rows)} | markdown={md} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M21_PIN=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
    return len(rows)
if __name__=='__main__':run()
