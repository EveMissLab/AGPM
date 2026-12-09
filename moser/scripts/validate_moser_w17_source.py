"""Byte-preserving canonical source validator; never rewrites formulas."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W17_FORMAL_SOURCE_2026-11-18.md'

def validate():
    raw=DOC.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or any(b<32 and b not in (9,10) for b in raw):
        raise ValueError('BOM/CR/NUL are forbidden')
    s=raw.decode('utf-8','strict')
    if any(x in s for x in ('\\[','\\]','\\(','\\)')):
        raise ValueError('only $...$ and $$...$$ delimiters allowed')
    matches=list(re.finditer(r'\$\$([\s\S]*?)\$\$',s))
    outside=re.sub(r'\$\$[\s\S]*?\$\$','',s)
    if s.count('$$')!=len(matches)*2 or not matches:
        raise ValueError('unmatched display math')
    inline=0;code=False
    for line in outside.splitlines():
        if line.strip().startswith('```'):
            code=not code;continue
        if code:continue
        v=re.sub(r'`[^`]*`','',line)
        count=len(re.findall(r'(?<!\\)\$',v))
        if count%2:raise ValueError('odd inline-dollar delimiters')
        inline+=count//2
    if code:raise ValueError('unclosed source code block')
    for token in ('W17.1','W17.2','677','412','1/4','1/8','2.995','W16','W15','不是','條件'):
        if token not in s:raise ValueError('missing essential source term '+token)
    print('SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes='+str(len(raw))+
          ' | display_blocks='+str(len(matches))+' | inline='+str(inline))

if __name__=='__main__':
    try:validate()
    except (OSError,UnicodeError,ValueError) as exc:
        print('SOURCE: FAIL | '+str(exc),file=sys.stderr);raise SystemExit(2)
