"""Canonical UTF-8 Markdown validation; no math delimiter conversions."""
from __future__ import annotations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'docs/agpm/AGPM_MOSER_W2_FORMAL_SOURCE_2026-11-15.md'

def validate(p=P):
    data=p.read_bytes()
    doc=data.decode('utf-8',errors='strict')
    if data.startswith(b'\xef\xbb\xbf'):raise ValueError('BOM forbidden')
    if any(ord(c)<32 and c not in ('\r','\n','\t') for c in doc):
        raise ValueError('invalid source control characters')
    if any(s in doc for s in ('\\(','\\)','\\[','\\]')):
        raise ValueError('only canonical $ or $$ math delimiters permitted')
    math=None;fenced=False;display=0
    for ln,line in enumerate(doc.splitlines(),1):
        if line.lstrip().startswith('```'):
            if math is not None:raise ValueError('code fence inside mathematical expression')
            fenced=not fenced;continue
        if fenced:continue
        i=0
        while i<len(line):
            if line[i]!='$' or (i>0 and line[i-1]=='\\'):
                i+=1;continue
            tag='$$' if line.startswith('$$',i) else '$'
            if math is None:
                math=tag
                if tag=='$$':display+=1
            elif math==tag:math=None
            else:raise ValueError('mixed formula delimiters line '+str(ln))
            i+=len(tag)
        if math=='$':raise ValueError('unclosed inline formula at '+str(ln))
    if math is not None or fenced:raise ValueError('unclosed math or code fence')
    return len(data),display

if __name__=='__main__':
    try:
        b,n=validate()
        print(f'SOURCE: PASS | strict UTF-8, canonical dollar delimiters | bytes={b} | displays={n}')
    except Exception as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
