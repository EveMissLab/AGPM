"""Strict UTF-8 canonical LaTeX delimiter and fixed claim-boundary validation."""
from __future__ import annotations
from pathlib import Path
import sys,re
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W13_FORMAL_SOURCE_2026-11-16.md'

def validate():
    raw=DOC.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or b'\x00' in raw:
        raise ValueError('UTF8 BOM, CR or zero byte rejected')
    s=raw.decode('utf8',errors='strict')
    if ('\\[' in s or '\\]' in s or '\\(' in s or '\\)' in s):
        raise ValueError('only canonical $ and $$ math delimiters permitted')
    blocks=s.count('$$')
    if blocks==0 or blocks%2:
        raise ValueError('unbalanced display math delimiter')
    # After deleting paired math display blocks, every remaining paragraph line
    # must contain an even number of unescaped inline dollar delimiters.
    stripped=re.sub(r'\$\$[\s\S]*?\$\$', '',s)
    for line in stripped.splitlines():
        if len(re.findall(r'(?<!\\)\$',line))%2:
            raise ValueError('unbalanced inline dollar math delimiter')
    if ('**不是** Moser' not in s or '未完成 Lean' not in s):
        raise ValueError('required theorem limits missing')
    print(f'SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes={len(raw)} | display_blocks={blocks//2} | inline={stripped.count(chr(36))//2}')
    return True

if __name__=='__main__':
    try:validate()
    except (ValueError,UnicodeError,OSError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr)
        raise SystemExit(2)
