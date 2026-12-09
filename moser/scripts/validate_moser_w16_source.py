"""Canonical UTF-8 Markdown validation; does not rewrite LaTeX source."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W16_FORMAL_SOURCE_2026-11-18.md'


def validate():
    data=DOC.read_bytes()
    if data.startswith(b'\xef\xbb\xbf') or b'\r' in data or b'\x00' in data:
        raise ValueError('BOM, CR or NUL in canonical source')
    t=data.decode('utf-8','strict')
    if any(s in t for s in ('\\[','\\]','\\(','\\)')):
        raise ValueError('noncanonical LaTeX math delimiter found')
    display=t.count('$$')
    if not display or display%2:raise ValueError('unbalanced display math')
    outside=re.sub(r'\$\$[\s\S]*?\$\$','',t)
    inline=0; fenced=False
    for line in outside.splitlines():
        if line.strip().startswith('```'):
            fenced=not fenced;continue
        if fenced:continue
        codefree=re.sub(r'`[^`]*`','',line)
        k=len(re.findall(r'(?<!\\)\$',codefree))
        if k%2:raise ValueError('unbalanced inline dollars on line '+line[:90])
        inline+=k//2
    if fenced:raise ValueError('unclosed code fence')
    for term in ('W16.1','W16.2','677','364','48','160','517','平手','9e64fad','W15','不是'):
        if term not in t:raise ValueError('missing formal statement or boundary: '+term)
    print('SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes='+str(len(data))+
          ' | displays='+str(display//2)+' | inline='+str(inline))

if __name__=='__main__':
    try:validate()
    except (ValueError,UnicodeError,OSError) as ex:
        print('SOURCE: FAIL | '+str(ex),file=sys.stderr);raise SystemExit(2)
