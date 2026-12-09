"""Strict UTF-8 and canonical $...$ / $$...$$ Markdown source validator."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'docs/agpm/AGPM_MOSER_W9_FORMAL_SOURCE_2026-11-16.md'

def validate(path=P):
    data=Path(path).read_bytes();s=data.decode('utf-8','strict')
    if data.startswith(b'\xef\xbb\xbf') or '\ufffd' in s:
        raise ValueError('BOM or replacement codepoint forbidden')
    if any(ord(ch)<32 and ch not in ('\n','\r','\t') for ch in s):
        raise ValueError('illegal control character')
    if any(mark in s for mark in ('\\(', '\\)', '\\[', '\\]')):
        raise ValueError('noncanonical math delimiter (use $ or $$ only)')
    state=None;fenced=False;displays=0
    for number,line in enumerate(s.splitlines(),1):
        if line.lstrip().startswith('```'):
            if state is not None:raise ValueError('code fence inside math block')
            fenced=not fenced;continue
        if fenced:continue
        # Inline Markdown code is not mathematical source.
        cleaned=re.sub(r'`[^`\n]*`','',line)
        i=0
        while i<len(cleaned):
            if cleaned[i]!='$' or (i and cleaned[i-1]=='\\'):
                i+=1;continue
            kind='$$' if cleaned.startswith('$$',i) else '$'
            if state is None:
                state=kind;displays+=int(kind=='$$')
            elif kind==state:state=None
            else:raise ValueError(f'mixed canonical math delimiters at line {number}')
            i+=len(kind)
        if state=='$':raise ValueError(f'unclosed inline math at line {number}')
    if state is not None or fenced:raise ValueError('unterminated math or source fence')
    if displays<8:raise ValueError('fewer than 8 display math blocks')
    return len(data),displays

if __name__=='__main__':
    try:
        n,displays=validate()
        print(f'SOURCE: PASS | strict UTF-8 canonical dollar delimiters | bytes={n} | displays={displays}')
    except (ValueError,OSError,UnicodeError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
