"""Formal UTF-8 Markdown delimiter validation (source of truth is on disk)."""
from __future__ import annotations
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'docs/agpm/AGPM_MOSER_W1_FORMAL_SOURCE_2026-11-15.md'

def validate(p=P):
    raw=p.read_bytes()
    txt=raw.decode('utf-8',errors='strict')
    if raw.startswith(b'\xef\xbb\xbf'):raise ValueError('UTF-8 BOM forbidden')
    if any(ord(c)<32 and c not in ('\r','\n','\t') for c in txt):
        raise ValueError('control character in canonical source')
    if any(s in txt for s in ('\\(','\\)','\\[','\\]')):
        raise ValueError('math delimiters must be $ or $$ only')
    math=None;fenced=False;display=0
    for ln,line in enumerate(txt.splitlines(),1):
        if line.strip().startswith('```'):
            if math is not None:raise ValueError('code fence within math')
            fenced=not fenced;continue
        if fenced:continue
        k=0
        while k<len(line):
            if line[k]!='$' or (k and line[k-1]=='\\'):
                k+=1;continue
            token='$$' if line.startswith('$$',k) else '$'
            if math is None:
                math=token
                if token=='$$':display+=1
            elif math==token:math=None
            else:raise ValueError('mixed math delimiter at line '+str(ln))
            k+=len(token)
        if math=='$':raise ValueError('unclosed inline math at line '+str(ln))
    if math is not None or fenced:raise ValueError('unclosed math/code fence')
    # Deliberately no Unicode escaping of source or LaTeX canonicalization.
    return len(raw),display

if __name__=='__main__':
    try:
        n,m=validate()
        print(f'SOURCE: PASS | strict UTF-8, canonical dollar delimiters | bytes={n} | displays={m}')
    except Exception as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
