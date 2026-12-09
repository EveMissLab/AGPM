"""Fail-closed M20 release bytes, file inventory and canonical UTF-8 math."""
from __future__ import annotations
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'

def check_math(raw):
    s=raw.decode('utf-8')
    for f in (r'\(',r'\)',r'\[',r'\]'):
        if f in s:raise ValueError('NONCANONICAL_MATH_DELIMITER: '+f)
    block_count=single_count=0
    fenced=False
    for line in s.splitlines():
        stripped=line.lstrip()
        if stripped.startswith('```'):
            fenced=not fenced;continue
        if fenced:continue
        pos=0
        while pos<len(line):
            if line[pos]=='$' and (pos==0 or line[pos-1]!='\\'):
                if pos+1<len(line) and line[pos+1]=='$':block_count+=1;pos+=2
                else:single_count+=1;pos+=1
            else:pos+=1
    if block_count%2 or single_count%2:raise ValueError('ODD_CANONICAL_MATH_DELIMITER')

def verify():
    manifest=json.loads(MANIFEST.read_bytes())
    if type(manifest) is not dict or set(manifest)!=set(('schema','parent_commit','execution_status','scope','files')):
        raise ValueError('MANIFEST_SCHEMA')
    if manifest['schema']!='agpm-m20-add-only-release-v1' or manifest['parent_commit']!='e38901a5b547b27e3724bf1da5de27d0a27f4ad1':raise ValueError('MANIFEST_PARENT')
    if manifest['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY':raise ValueError('FAKE_WINDOWS_STATUS')
    scope=manifest['scope']
    expected={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,'general_cad':False}
    if type(scope) is not dict or scope!=expected or any(type(v) is not bool for v in scope.values()):raise ValueError('MANIFEST_SCOPE')
    entries=manifest['files']
    if type(entries) is not list or not entries:raise ValueError('NO_RELEASE_FILES')
    names=[]
    for row in entries:
        if type(row) is not dict or set(row)!=set(('path','bytes','sha256')):raise ValueError('RELEASE_ROW_SCHEMA')
        p=row['path']
        if type(p) is not str or not p or '\\' in p or Path(p).is_absolute() or '..' in Path(p).parts:raise ValueError('UNSAFE_RELEASE_PATH')
        names.append(p)
        raw=(ROOT/p).read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('RELEASE_SHA_MISMATCH:'+p)
        if p.endswith(('.md','.py','.ps1','.json','.txt')):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or b'\x00' in raw:raise ValueError('CANONICAL_UTF8_LF_ERROR:'+p)
            raw.decode('utf-8')
        if p.endswith('.md'):check_math(raw)
    if names!=sorted(set(names)):raise ValueError('RELEASE_ORDER_OR_DUPLICATES')
    current=sorted(str(p.relative_to(ROOT)).replace('\\','/') for p in ROOT.rglob('*')
                   if p.is_file() and not any(x in p.parts for x in ('__pycache__','.pytest_cache')) and p.name!='SHA256_MANIFEST.json')
    if names!=current:raise ValueError('UNMANIFESTED_FILES:'+repr(sorted(set(current)-set(names))[:5]))
    print(f'M20_RELEASE: PASS | entries={len(entries)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M19_PARENT_PIN=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')

if __name__=='__main__':verify()
