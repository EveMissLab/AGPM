"""M23 cross-platform release verification, never rewrites historical files."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
MANIFEST='SHA256_MANIFEST.json'
sys.path.insert(0,str(ROOT/'M23_DELTA_ONLY/scripts'))
from validate_canonical_math import validate as validate_math

def verify():
    j=json.loads((ROOT/MANIFEST).read_text('utf-8'))
    if type(j) is not dict or set(j)!=set(('schema','parent_commit','execution_status','files','scope_guards','counts')):
        raise ValueError('MANIFEST_FIELDS')
    if j['schema']!='agpm-m23-release-v1' or j['parent_commit']!='a7f959297973b8638e5ee7103ab8c5cf80b42b4d':
        raise ValueError('MANIFEST_PARENT_OR_SCHEMA')
    if j['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY':raise ValueError('HISTORY_REWRITE')
    if j['scope_guards']!={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'general_cad':False,'lean_checked':False}:
        raise ValueError('RELEASE_PROOF_SCOPE_PROMOTION')
    actual=[]
    for f in sorted(ROOT.rglob('*'),key=lambda q:q.relative_to(ROOT).as_posix()):
        if not f.is_file():continue
        rel=f.relative_to(ROOT).as_posix()
        if '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        if rel==MANIFEST:continue
        b=f.read_bytes()
        actual.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
        if f.suffix.lower() in ('.md','.py','.json','.ps1','.txt'):
            if b.startswith(b'\xef\xbb\xbf') or b'\r' in b or not b.endswith(b'\n'):
                raise ValueError('TEXT_ENCODING_OR_NEWLINE:'+rel)
            b.decode('utf-8',errors='strict')
    if j['files']!=actual:raise ValueError('RELEASE_INVENTORY_OR_SHA256_MISMATCH')
    if len(actual)<55:raise ValueError('RELEASE_FILE_MINIMUM')
    n,d,i=validate_math()
    if j['counts']!={'fixtures':34,'certificates':30,'unknown':4,'unit_tests':261,'stress_sources':120,'stress_rational_samples':2880}:
        raise ValueError('RELEASE_COUNTERS_CHANGED')
    print(f'M23_RELEASE: PASS | entries={len(actual)} | markdown={n} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M22_PARENT_PINNED | RH=false | GENERAL_CAD=false | LEAN=false')
    return True
if __name__=='__main__':verify()
