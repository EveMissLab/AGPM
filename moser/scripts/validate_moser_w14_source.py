"""Verify UTF-8 canonical raw research source and its theorem-scope guards."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W14_FORMAL_SOURCE_2026-11-16.md'

def validate():
    raw=DOC.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or b'\x00' in raw:
        raise ValueError('BOM, CR or NUL rejected')
    s=raw.decode('utf8',errors='strict')
    if any(t in s for t in ('\\[','\\]','\\(','\\)')):
        raise ValueError('noncanonical math delimiters')
    blocks=s.count('$$')
    if not blocks or blocks%2:raise ValueError('unbalanced display math')
    remainder=re.sub(r'\$\$[\s\S]*?\$\$','',s)
    for line in remainder.splitlines():
        if len(re.findall(r'(?<!\\)\$',line))%2:
            raise ValueError('unbalanced inline dollars in: '+line[:80])
    for claim in ('**不是** Moser','未完成 Lean','725','364','W14.1','W14.3'):
        if claim not in s:raise ValueError('missing proof/scope statement: '+claim)
    print(f'SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes={len(raw)} | displays={blocks//2} | inline={sum(len(re.findall(r"(?<!\\)\$", line)) for line in remainder.splitlines())//2}')
    return True

if __name__=='__main__':
    try:validate()
    except (ValueError,UnicodeError,OSError) as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr);raise SystemExit(2)
