"""Independent release gate: paths, raw SHA-256, UTF-8/LF and math delimiters.

This checks only publication integrity and schema limits, not mathematics.
"""
from __future__ import annotations
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'
SCHEMA='agpm-m19-degenerate-cad-add-only-release-sha256-v1'
PARENT='9c428d4c0c105c6987249c711b0d3b6c851d116c'


def check_math(text):
    """Validate only canonical `$` or `$$` source math, ignore fenced and inline code."""
    fenced=False;math=None
    for lineno,line in enumerate(text.splitlines(),1):
        if line.lstrip().startswith('```'):
            if math is not None:raise ValueError(f'UNFINISHED_MATH_BEFORE_FENCE:{lineno}')
            fenced=not fenced;continue
        if fenced:continue
        tick=False;pos=0
        while pos<len(line):
            c=line[pos]
            if c=='`':
                tick=not tick;pos+=1;continue
            if tick:
                pos+=1;continue
            if c=='\\' and pos+1<len(line) and line[pos+1] in ('(',')','[',']'):
                raise ValueError(f'NONCANONICAL_MATH_DELIMITER:{lineno}')
            if c=='$' and not (pos>0 and line[pos-1]=='\\'):
                width=2 if pos+1<len(line) and line[pos+1]=='$' else 1
                if math is None:
                    math=width
                elif math==width:
                    math=None
                else:
                    raise ValueError(f'MIXED_MATH_DELIMITER:{lineno}')
                pos+=width;continue
            pos+=1
        if tick:raise ValueError(f'UNBALANCED_BACKTICK:{lineno}')
        if math==1:raise ValueError(f'INLINE_MATH_SPANS_LINES:{lineno}')
    if fenced or math is not None:raise ValueError('UNBALANCED_FENCE_OR_MATH')


def check():
    m=json.loads(MANIFEST.read_text('utf-8'))
    if type(m) is not dict or set(m)!=set(('schema','parent_commit','files','scope','source_counts','execution_status')):
        raise ValueError('INVALID_RELEASE_FIELDS')
    if m['schema']!=SCHEMA or m['parent_commit']!=PARENT:raise ValueError('WRONG_M18_BASE')
    rows=m['files'];seen=set()
    if type(rows) is not list or len(rows)<70:raise ValueError('UNEXPECTED_RELEASE_FILE_INVENTORY')
    for r in rows:
        if type(r) is not dict or set(r)!=set(('path','bytes','sha256')):raise ValueError('INVALID_RELEASE_ROW')
        p=r['path']
        if type(p) is not str or not p or '\\' in p or p.startswith('/') or '..' in Path(p).parts:
            raise ValueError('UNSAFE_RELEASE_PATH')
        if p in seen or p=='SHA256_MANIFEST.json':raise ValueError('DUPLICATE_OR_CYCLIC_MANIFEST')
        seen.add(p);raw=(ROOT/p).read_bytes()
        if len(raw)!=r['bytes'] or hashlib.sha256(raw).hexdigest()!=r['sha256']:
            raise ValueError('RELEASE_SHA_OR_SIZE_BAD '+p)
        if p.endswith(('.md','.py','.ps1','.json','.txt')):
            if b'\xef\xbb\xbf'==raw[:3] or b'\r' in raw:raise ValueError('NOT_UTF8_LF '+p)
            text=raw.decode('utf-8')
            if p.endswith('.md'):check_math(text)
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
    expected=seen|{'SHA256_MANIFEST.json'}
    if actual!=expected:raise ValueError('EXTRA_OR_MISSING_RELEASE_FILES: '+repr(sorted(actual^expected)[:10]))
    source=m['source_counts']
    if source!={'m18_originals':41,'m19_new':28,'certified':69,'m18_historical_unknown_recaptured':3}:
        raise ValueError('SOURCE_SCOPE_UNEXPECTED')
    scope=m['scope']
    must=['rh_proved','grh_proved','bsd_proved','lean_checked','general_cad','general_quantifier_elimination']
    if set(scope)!=set(must) or any(type(scope[k]) is not bool or scope[k] for k in must):
        raise ValueError('FORGED_PROOF_SCOPE')
    if m['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY':raise ValueError('FALSE_WINDOWS_STATUS')
    print(f'M19_RELEASE: PASS | entries={len(rows)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M18_PIN=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
    return True
if __name__=='__main__':
    check()
