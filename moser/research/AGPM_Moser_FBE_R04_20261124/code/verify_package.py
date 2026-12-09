"""Manifest, UTF-8 LF, and canonical math delimiter guard for final release."""
from __future__ import annotations
import hashlib,re,sys
from pathlib import Path


def check_math(text):
    """Verify one consistent $...$ and $$...$$ source scheme outside fenced code.
    Deliberately does not change or normalize any input mathematics.
    """
    state=None;fenced=False;line_no=0
    for line in text.splitlines(keepends=True):
        line_no+=1
        if line.lstrip().startswith('```'):
            fenced=not fenced
            continue
        if fenced:continue
        if '\\(' in line or '\\)' in line or '\\[' in line or '\\]' in line:
            raise ValueError(f'forbidden math delimiter at line {line_no}')
        i=0;in_backticks=False
        while i<len(line):
            if line[i]=='`':in_backticks=not in_backticks;i+=1;continue
            if not in_backticks and line[i]=='$' and (i==0 or line[i-1]!='\\'):
                block=line[i:i+2]=='$$'
                typ='block' if block else 'inline'
                if state is None:state=typ
                elif state==typ:state=None
                else: raise ValueError(f'mixed math delimiters near line {line_no}')
                i+=2 if block else 1
            else:i+=1
    if fenced:raise ValueError('unterminated fenced code')
    if state is not None:raise ValueError(f'unterminated math delimiter type {state}')


def verify(root:Path):
    root=Path(root)
    mfile=root/'MANIFEST.sha256'
    actual={}
    for f in root.rglob('*'):
        if not f.is_file() or f==mfile:continue
        rel=f.relative_to(root).as_posix()
        if '__pycache__/' in rel or rel.endswith('.pyc'):raise ValueError(f'transient cache included: {rel}')
        data=f.read_bytes();actual[rel]=hashlib.sha256(data).hexdigest()
        if f.suffix in {'.py','.md','.json','.txt','.csv'}:
            text=data.decode('utf-8','strict')
            if data.startswith(b'\xef\xbb\xbf') or '\r' in text:raise ValueError(f'not UTF-8 LF: {rel}')
            if text and not text.endswith('\n'):raise ValueError(f'missing newline: {rel}')
            if f.suffix=='.md':check_math(text)
    assert mfile.is_file(),'missing MANIFEST.sha256'
    listed={}
    for line in mfile.read_text('utf-8').splitlines():
        if not line.strip():continue
        digest,rel=line.split('  ',1)
        assert rel not in listed and len(digest)==64
        listed[rel]=digest
    assert listed==actual, f'manifest mismatch, missing={set(actual)-set(listed)}, extra={set(listed)-set(actual)}, changed={[f for f in actual if f in listed and actual[f]!=listed[f]]}'
    return {'verdict':'PASS','verified_hashes':len(listed),'utf8_lf_and_canonical_math_checked':True}

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
    print(verify(root))
