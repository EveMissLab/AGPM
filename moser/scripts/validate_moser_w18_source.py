"""Strict UTF-8/LF and canonical dollar-only math delimiter source validation."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W18_FORMAL_SOURCE_2026-11-18.md'

def validate():
    raw=DOC.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or any(v<32 and v not in (9,10) for v in raw):
        raise ValueError('BOM, CR, NUL or other control character')
    body=raw.decode('utf-8','strict')
    if any(marker in body for marker in ('\\[','\\]','\\(','\\)')):
        raise ValueError('noncanonical LaTex delimiter')
    display=list(re.finditer(r'\$\$([\s\S]*?)\$\$',body))
    if not display or body.count('$$')!=2*len(display):raise ValueError('unmatched display delimiters')
    rest=re.sub(r'\$\$[\s\S]*?\$\$','',body)
    code=False;inline=0
    for line in rest.splitlines():
        if line.strip().startswith('```'):
            code=not code;continue
        if code:continue
        stripped=re.sub(r'`[^`]*`','',line)
        n=len(re.findall(r'(?<!\\)\$',stripped))
        if n%2:raise ValueError('unmatched inline math marker')
        inline+=n//2
    if code:raise ValueError('unclosed fenced block')
    for token in ('W18.1','W18.2','W17','W16','W15','677','412','128','Cayley','條件性','有理數'):
        if token not in body:raise ValueError('essential source content missing: '+token)
    print(f'SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes={len(raw)} | displays={len(display)} | inline={inline}')

if __name__=='__main__':
    try:validate()
    except (OSError,UnicodeError,ValueError) as error:
        print('SOURCE: FAIL | '+str(error),file=sys.stderr);raise SystemExit(2)
