"""Validate the exact UTF-8 Markdown canonical mathematical source."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W19_FORMAL_SOURCE_2026-11-18.md'


def validate():
    raw=DOC.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or any(x<32 and x not in (9,10) for x in raw):
        raise ValueError('BOM/CR/NUL/control character in source')
    content=raw.decode('utf-8','strict')
    if any(x in content for x in ('\\[','\\]','\\(','\\)')):
        raise ValueError('noncanonical LaTex delimiter')
    blocks=re.findall(r'\$\$([\s\S]*?)\$\$',content)
    if not blocks or content.count('$$')!=len(blocks)*2:
        raise ValueError('unbalanced display math')
    outside=re.sub(r'\$\$[\s\S]*?\$\$','',content)
    fence=False;inline=0
    for ln in outside.splitlines():
        if ln.lstrip().startswith('```'):
            fence=not fence;continue
        if fence:continue
        ln=re.sub(r'`[^`]*`','',ln)
        count=len(re.findall(r'(?<!\\)\$',ln))
        if count%2:raise ValueError('unbalanced inline math')
        inline+=count//2
    if fence:raise ValueError('unclosed code fence')
    for token in ('W19.1','W19.2','W19.3','W19.4','677','412','128','Cayley','已驗證','未完成'):
        if token not in content:raise ValueError('canonical content missing: '+token)
    print(f'SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes={len(raw)} | display_blocks={len(blocks)} | inline={inline}')
    return True

if __name__=='__main__':
    try:validate()
    except (OSError,ValueError,UnicodeError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr);raise SystemExit(2)
