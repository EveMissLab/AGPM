"""Validate submitted canonical UTF-8 Markdown with dollar-only math delimiters."""
from __future__ import annotations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'docs/agpm/AGPM_MOSER_W7_FORMAL_SOURCE_2026-11-15.md'

def validate(path=P):
    b=Path(path).read_bytes()
    src=b.decode('utf-8','strict')
    if b.startswith(b'\xef\xbb\xbf') or '\ufffd' in src:
        raise ValueError('BOM or replacement codepoint forbidden')
    if any(ord(x)<32 and x not in '\n\r\t' for x in src):
        raise ValueError('illegal control character')
    if any(e in src for e in ('\\(','\\)','\\[','\\]')):
        raise ValueError('noncanonical math delimiters')
    math=None;fenced=False;displays=0
    for ln,line in enumerate(src.splitlines(),1):
        if line.lstrip().startswith('```'):
            if math is not None:raise ValueError('fence inside math')
            fenced=not fenced
            continue
        if fenced:continue
        p=0
        while p<len(line):
            if line[p]!='$' or (p>0 and line[p-1]=='\\'):
                p+=1;continue
            tag='$$' if line.startswith('$$',p) else '$'
            if math is None:
                math=tag
                displays+=int(tag=='$$')
            elif math==tag:math=None
            else:raise ValueError('mixed math markers at line '+str(ln))
            p+=len(tag)
        if math=='$':raise ValueError('unclosed inline math at line '+str(ln))
    if math or fenced:raise ValueError('unclosed display math or code fence')
    if displays<8:raise ValueError('missing formal display equations')
    return len(b),displays

if __name__=='__main__':
    try:
        n,d=validate()
        print(f'SOURCE: PASS | strict UTF-8 canonical dollar delimiters | bytes={n} | displays={d}')
    except (ValueError,OSError,UnicodeError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
