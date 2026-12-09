"""Fail-closed M17 release integrity and formal-source delimiter validation."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'

def math_syntax(text):
    if '\\(' in text or '\\)' in text or '\\[' in text or '\\]' in text:
        raise ValueError('CANONICAL_MATH_DELIMITER_ONLY')
    fence=False;state=None
    for line in text.split('\n'):
        if line.strip().startswith('```') or line.strip().startswith('~~~'):
            fence=not fence;continue
        if fence:continue
        code=False;i=0
        while i<len(line):
            c=line[i]
            if c=='`':code=not code;i+=1;continue
            if code or c!='$' or (i>0 and line[i-1]=='\\'):i+=1;continue
            dbl=(i+1<len(line) and line[i+1]=='$')
            if dbl:
                if state not in (None,'display'):raise ValueError('MATH_MODE_NESTING')
                state=None if state=='display' else 'display'
                i+=2
            else:
                if state not in (None,'inline'):raise ValueError('MATH_MODE_NESTING')
                state=None if state=='inline' else 'inline'
                i+=1
    if fence or state:raise ValueError('UNBALANCED_MARKDOWN_MATH_OR_FENCE')

def run():
    doc=json.loads(MANIFEST.read_text('utf-8'))
    if doc['schema']!='agpm-m17-release-sha256-v1' or doc['parent_commit']!='8c7c479e5f51c35463c543242ffda8ea13967eb9':raise ValueError('RELEASE_SOURCE_INVALID')
    rows=doc['entries']
    if type(rows) is not list or len(rows)<65:raise ValueError('INCOMPLETE_RELEASE_MANIFEST')
    listed=[]
    for item in rows:
        if type(item) is not dict or set(item)!={'path','bytes','sha256'}:raise ValueError('MANIFEST_ROW_SHAPE')
        path=item['path']
        if type(path) is not str or path.startswith('/') or '\\' in path or '..' in Path(path).parts or not path:raise ValueError('UNSAFE_PATH')
        f=ROOT/path
        raw=f.read_bytes()
        if len(raw)!=item['bytes'] or hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('SHA_OR_SIZE_CHANGED:'+path)
        if path.endswith(('.md','.py','.ps1','.json','.txt')):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('UTF8_LF_CANONICAL_REQUIRED:'+path)
            text=raw.decode('utf-8')
            if path.endswith('.md'):math_syntax(text)
        listed.append(path)
    files={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file()
           and f.name!='SHA256_MANIFEST.json' and '__pycache__' not in f.parts and f.suffix not in ('.pyc','.pyo')}
    if set(listed)!=files or len(listed)!=len(files):raise ValueError('RELEASE_FILE_INVENTORY_DIFF')
    for key,value in doc['scope_guards'].items():
        if type(value) is not bool or value:raise ValueError('FORBIDDEN_CLAIM_FLAG_'+key)
    print(f'M17_RELEASE: PASS | entries={len(rows)} | canonical_UTF8_math=PASS | SHA256=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
    return len(rows)

if __name__=='__main__':run()
