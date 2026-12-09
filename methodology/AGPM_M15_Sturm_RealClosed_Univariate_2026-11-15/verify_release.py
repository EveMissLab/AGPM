"""Verify exactly the distributed M15 UTF-8 canonical bytes and SHA-256 list.

Does NOT infer mathematical soundness merely from a passing digest.
"""
from pathlib import Path
import json,hashlib,re

ROOT=Path(__file__).resolve().parent
MANIFEST='SHA256_MANIFEST.json'


def relative_safe(path):
    p=Path(path)
    return (type(path) is str and path and not path.startswith('/') and
            '\\' not in path and path==p.as_posix() and '..' not in p.parts)


def validate_math(raw,filename):
    if raw.startswith(b'\xef\xbb\xbf'):raise ValueError('UTF8_BOM_'+filename)
    if b'\r' in raw:raise ValueError('NON_LF_TEXT_'+filename)
    data=raw.decode('utf-8',errors='strict')
    # Remove literal fenced code, in which punctuation may be example syntax.
    scrub=re.sub(r'(?ms)^```[^\n]*\n.*?^```[^\n]*$', '',data)
    if re.search(r'\\\(|\\\)|\\\[|\\\]',scrub):raise ValueError('UNCANONICAL_LATEX_DELIMITER_'+filename)
    state=0 # 0 text; 1 inline math; 2 block math
    i=0
    while i<len(scrub):
        if scrub[i]=='\\': i+=2;continue
        if scrub[i]=='$':
            if scrub.startswith('$$',i):
                if state==1:raise ValueError('DISPLAY_IN_INLINE_'+filename)
                state=0 if state==2 else 2;i+=2;continue
            if state==2:raise ValueError('INLINE_IN_DISPLAY_'+filename)
            state=0 if state==1 else 1
        i+=1
    if state:raise ValueError('UNBALANCED_LATEX_DOLLAR_'+filename)
    return True


def verify():
    m=json.loads((ROOT/MANIFEST).read_text('utf-8'))
    if type(m) is not dict or set(m)!={'schema','parent_commit','entries','scope_guards'} or m['schema']!='agpm-m15-add-only-release-sha256-v1':raise ValueError('MANIFEST_SCHEMA')
    if m['parent_commit']!='7a62526c8a4f621ca07e3a66f3a2dceaedb71290':raise ValueError('PARENT_PIN')
    if m['scope_guards']!={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'complete_multivariate_qe':False,'lean_coq_checked':False}:raise ValueError('PROOF_GUARD')
    found={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!=MANIFEST}
    entries=m['entries']
    if type(entries) is not list or len(entries)<20:raise ValueError('TOO_FEW_MANIFEST_ENTRIES')
    names=set()
    for row in entries:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'} or not relative_safe(row['path']):raise ValueError('INVALID_ENTRY')
        if row['path'] in names:raise ValueError('DUPLICATE_ENTRY')
        names.add(row['path'])
        raw=(ROOT/row['path']).read_bytes()
        if type(row['bytes']) is not int or type(row['sha256']) is not str or row['bytes']!=len(raw) or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('SHA256_OR_LENGTH_FAILED: '+row['path'])
        if Path(row['path']).suffix in ('.md','.json','.py','.ps1','.txt'):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('UTF8_LF_SOURCE_FAILED: '+row['path'])
            raw.decode('utf-8')
            if Path(row['path']).suffix=='.md':validate_math(raw,row['path'])
    if found!=names:raise ValueError('UNMANIFESTED_OR_MISSING_FILES: '+str(sorted(found^names)))
    print(f'M15_RELEASE: PASS | entries={len(entries)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | RH=false | GRH=false | BSD=false | LEAN=false | MULTIVARIATE_QE=false')
    return len(entries)

if __name__=='__main__':verify()
