"""Fail-closed raw UTF-8 math-delimiter and source-byte check for W20 canonical MD."""
from __future__ import annotations
from pathlib import Path
import re,sys
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/agpm/AGPM_MOSER_W20_FORMAL_SOURCE_2026-11-18.md'

def validate():
    b=DOC.read_bytes()
    if b.startswith(b'\xef\xbb\xbf') or b'\r' in b or not b.endswith(b'\n'):
        raise ValueError('W20 requires BOM-free LF-only UTF-8 with trailing newline')
    s=b.decode('utf-8',errors='strict')
    if any(ord(c)<32 and c not in '\n\t' for c in s):raise ValueError('control characters in source')
    if r'\(' in s or r'\)' in s or r'\[' in s or r'\]' in s:
        raise ValueError('not canonical math delimiters; only dollar delimiters')
    cleaned=[];code=False;fence=0
    for line in s.splitlines(keepends=True):
        if line.startswith('```'):
            code=not code;fence+=1
            continue
        if not code:
            cleaned.append(line)
    if code or fence%2:raise ValueError('unpaired code fence')
    body=''.join(cleaned)
    # Each '$$' is a whole display delimiter. Forbid inline math spanning lines,
    # and ensure all dollar pairs in the source are matched without guessing.
    n_display=body.count('$$')
    if n_display%2:raise ValueError('unpaired display math marker')
    body_without_display=re.sub(r'\$\$.*?\$\$','',body,flags=re.S)
    if body_without_display.count('$')%2:raise ValueError('unpaired inline math marker')
    for line in body_without_display.splitlines():
        if line.count('$')%2:raise ValueError('inline math crossing line')
    if n_display<10 or body_without_display.count('$')<10:
        raise ValueError('formal proof missing expected math sections')
    print('SOURCE: PASS | strict UTF-8 LF canonical dollars | bytes=%d | display_blocks=%d | inline=%d' %
          (len(b),n_display//2,body_without_display.count('$')//2))
    return True

if __name__=='__main__':
    try:validate()
    except Exception as e:
        print('SOURCE: FAIL | '+str(e),file=sys.stderr);sys.exit(1)
