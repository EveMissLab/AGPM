"""Check submitted UTF-8 mathematical source without changing math delimiters."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W15_FORMAL_SOURCE_2026-11-16.md'

def validate():
    b=DOC.read_bytes()
    if b.startswith(b'\xef\xbb\xbf') or b'\r' in b or b'\x00' in b:
        raise ValueError('BOM, CR or NUL rejected')
    s=b.decode('utf-8',errors='strict')
    if any(z in s for z in ('\\[','\\]','\\(','\\)')):
        raise ValueError('noncanonical LaTeX delimiter')
    blocks=s.count('$$')
    if not blocks or blocks%2:raise ValueError('unbalanced display math')
    other=re.sub(r'\$\$[\s\S]*?\$\$','',s)
    in_code=False;inline_count=0
    for line in other.splitlines():
        if line.strip().startswith('```'):
            in_code=not in_code
            continue
        if in_code:continue
        # Inline code spans are literal instructions; exclude from math check.
        scrub=re.sub(r'`[^`]*`','',line)
        n=len(re.findall(r'(?<!\\)\$',scrub))
        if n%2:raise ValueError('unbalanced inline $ on line: '+line[:100])
        inline_count+=n//2
    for mark in ('W15.1','W15.2','677','48','364','**沒有**','Lean','W3'):
        if mark not in s:raise ValueError('missing scope or result declaration '+mark)
    print('SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes='+str(len(b))+ ' | display_blocks='+str(blocks//2)+' | inline='+str(inline_count))

if __name__=='__main__':
    try:validate()
    except (ValueError,UnicodeError,OSError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
