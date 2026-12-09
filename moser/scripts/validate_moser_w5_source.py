"""Validate canonical W5 UTF-8 Markdown, with only dollar math delimiters."""
from __future__ import annotations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'docs/agpm/AGPM_MOSER_W5_FORMAL_SOURCE_2026-11-15.md'

def validate(p=P):
    data=p.read_bytes()
    source=data.decode('utf-8',errors='strict')
    if data.startswith(b'\xef\xbb\xbf'):raise ValueError('BOM forbidden')
    if any(ord(c)<32 and c not in ('\t','\r','\n') for c in source):
        raise ValueError('control character forbidden')
    if any(s in source for s in ('\\(','\\)','\\[','\\]')):
        raise ValueError('noncanonical LaTeX delimiter')
    mode=None; code=False; display=0
    for no,line in enumerate(source.splitlines(),1):
        if line.lstrip().startswith('```'):
            if mode is not None:raise ValueError('fence opened while inside math')
            code=not code;continue
        if code:continue
        k=0
        while k<len(line):
            if line[k]!='$' or (k>0 and line[k-1]=='\\'):
                k+=1;continue
            token='$$' if line.startswith('$$',k) else '$'
            if mode is None:
                mode=token
                if token=='$$':display+=1
            elif mode==token:mode=None
            else:raise ValueError('mixed delimiter at line '+str(no))
            k+=len(token)
        if mode=='$':raise ValueError('unclosed inline formula at line '+str(no))
    if mode is not None or code:raise ValueError('unclosed math or code block')
    return len(data),display

if __name__=='__main__':
    try:
        b,n=validate()
        print(f'SOURCE: PASS | UTF-8 canonical dollar delimiters | bytes={b} | displays={n}')
    except (ValueError,OSError,UnicodeError) as exc:
        print('SOURCE: FAIL | '+str(exc),file=sys.stderr)
        raise SystemExit(2)
