"""Strict UTF-8 Markdown canonical-dollar-only source validation."""
from pathlib import Path
import re,sys
p=Path(__file__).resolve().parents[1]/'docs/agpm/AGPM_MOSER_W12_FORMAL_SOURCE_2026-11-16.md'
b=p.read_bytes()
if b.startswith(b'\xef\xbb\xbf') or b'\r' in b:raise SystemExit('SOURCE FAIL: BOM or CR')
s=b.decode('utf8',errors='strict')
if '\\(' in s or '\\)' in s or '\\[' in s or '\\]' in s:
    raise SystemExit('SOURCE FAIL: noncanonical math delimiter')
if s.count('$$')%2 or (s.replace('$$','').count('$')%2):
    raise SystemExit('SOURCE FAIL: unbalanced canonical math delimiter')
if not s.endswith('\n') or '\x00' in s:raise SystemExit('SOURCE FAIL: invalid source text')
if len(s)<3200:raise SystemExit('SOURCE FAIL: insufficient formal source')
print(f'SOURCE: PASS | strict UTF-8 canonical dollar delimiters | bytes={len(b)} | displays={s.count("$$")//2} | inline={s.replace("$$","").count("$")//2}')
