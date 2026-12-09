"""Canonical UTF-8, LF, no BOM, and only $ / $$ TeX delimiters in Markdown.

Does not modify source bytes; counts delimiters excluding fenced code blocks.
"""
from __future__ import annotations
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def check():
    found=inline=display=0
    for p in sorted(ROOT.rglob('*.md'),key=lambda p:p.relative_to(ROOT).as_posix()):
        data=p.read_bytes()
        if data.startswith(b'\xef\xbb\xbf') or b'\r' in data or not data.endswith(b'\n'):raise ValueError('NONCANONICAL_MARKDOWN:'+str(p))
        s=data.decode('utf-8');code=False;block=False
        for ln in s.splitlines():
            if ln.lstrip().startswith('```'):
                code=not code;continue
            if code:continue
            if '\\(' in ln or '\\)' in ln or '\\[' in ln or '\\]' in ln:
                raise ValueError('NONCANONICAL_FORMULA_DELIMITER:'+p.name)
            for tok in re.findall(r'(?<!\\)\$\$|(?<!\\)\$',ln):
                if tok=='$$':block=not block;display+=1
                else:
                    if block:raise ValueError('INLINE_FORMULA_INSIDE_DISPLAY')
                    inline+=1
        if code or block:raise ValueError('UNBALANCED_FENCE_OR_DISPLAY:'+p.name)
        if inline%2 or display%2:raise ValueError('UNBALANCED_MATH_DELIMITER:'+p.name)
        found+=1
    print(f'M28_CANONICAL_MATH: PASS | markdown={found} inline_pairs={inline//2} display_pairs={display//2} UTF8_LF_ONLY')
    return found
if __name__=='__main__':check()
