"""Validate every M14 release byte and every canonical UTF-8 Markdown source."""
from __future__ import annotations
from pathlib import Path
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'


def is_source_safe(path):
    if type(path) is not str or not path or '\\' in path:
        return False
    q=Path(path)
    return (not q.is_absolute() and '..' not in q.parts and path!='SHA256_MANIFEST.json'
            and not any(x.startswith('.') for x in q.parts))


def check_math(raw):
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('MARKDOWN_UTF8_OR_LF')
    text=raw.decode('utf-8','strict')
    # Ignore fenced code blocks, where PowerShell $vars and shell fragments are literals.
    filtered=[];fence=False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):
            fence=not fence
            continue
        if not fence:filtered.append(line)
    if fence:raise ValueError('UNBALANCED_CODE_FENCES')
    s='\n'.join(filtered)
    if re.search(r'\\[\[\]\(\)]',s):
        raise ValueError('NONCANONICAL_LATEX_DELIMITER')
    # In prose the only mathematical delimiters are paired $ and $$.
    i=0;state=None
    while i<len(s):
        if s[i]=='\\' and i+1<len(s) and s[i+1]=='$':
            i+=2;continue
        if s[i]=='$':
            tag='$$' if i+1<len(s) and s[i+1]=='$' else '$'
            if state is None:state=tag
            elif state==tag:state=None
            else:raise ValueError('CROSS_NESTED_MATH_DELIMITER')
            i+=len(tag);continue
        i+=1
    if state is not None:raise ValueError('UNBALANCED_MATH_DELIMITER')
    return True


def release_files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts and p.suffix!='.pyc'
                  and p.name!='SHA256_MANIFEST.json'
                  and not any(x.startswith('.') for x in p.relative_to(ROOT).parts))


def run():
    if not MANIFEST.is_file():raise ValueError('MANIFEST_MISSING')
    m=json.loads(MANIFEST.read_text('utf-8'))
    if type(m) is not dict or set(m)!= {'schema','upstream_commit','entries','scope_guards'}:
        raise ValueError('MANIFEST_SCHEMA')
    if m['schema']!='agpm-m14-sha256-release-v1' or m['upstream_commit']!='13e8dbbe6e1483a26d220d7ed5fcb748988b4c67':
        raise ValueError('MANIFEST_ID')
    if m['scope_guards']!={'rh_proved':False,'grh_proved':False,'bsd_proved':False,
                           'complete_quantifier_elimination':False,'lean_coq_checked':False}:
        raise ValueError('MANIFEST_SCOPE_GUARDS')
    rows=m['entries']
    if type(rows) is not list or len(rows)<25:raise ValueError('ENTRY_COUNT')
    ids=[]
    for r in rows:
        if type(r) is not dict or set(r)!= {'path','bytes','sha256'}:
            raise ValueError('ROW_FIELDS')
        path=r['path']
        if not is_source_safe(path):raise ValueError('UNSAFE_PATH')
        p=ROOT/path
        if not p.is_file():raise ValueError('MISSING_FILE:'+path)
        b=p.read_bytes()
        if type(r['bytes']) is not int or len(b)!=r['bytes'] or type(r['sha256']) is not str or hashlib.sha256(b).hexdigest()!=r['sha256']:
            raise ValueError('BYTES_OR_SHA_MISMATCH:'+path)
        if p.suffix.lower()=='.md':check_math(b)
        ids.append(path)
    if ids!=sorted(set(ids)) or set(ids)!={p.relative_to(ROOT).as_posix() for p in release_files()}:
        raise ValueError('NONEXHAUSTIVE_OR_DUPLICATE_MANIFEST')
    print(f'M14_RELEASE: PASS | entries={len(ids)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | RH=false | GRH=false | BSD=false | LEAN=false')
    return len(ids)
if __name__=='__main__':run()
