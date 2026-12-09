"""Read-only UTF-8 LF canonical source delimiter validation for all .md."""
from __future__ import annotations
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def check(path):
    raw=path.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or not raw.endswith(b'\n'):
        raise ValueError('UTF8_BOM_CRLF_OR_MISSING_END_NL:'+str(path))
    s=raw.decode('utf-8',errors='strict')
    if re.search(r'(?<!\\)\\\(|(?<!\\)\\\)|(?<!\\)\\\[|(?<!\\)\\\]',s):
        raise ValueError('UNCANONICAL_MATH_DELIMITER:'+str(path))
    block=False;display=False;inline=0;dcount=0
    for row in s.split('\n'):
        if row.lstrip().startswith('```'):
            block=not block;continue
        if block:continue
        # Inline Markdown code is literal syntax, not mathematical source.
        visible=re.sub(r'`[^`]*`','',row)
        z=visible.strip()
        if z=='$$':
            if inline%2:raise ValueError('DISPLAY_OPEN_WITH_UNCLOSED_INLINE')
            display=not display;dcount+=1;continue
        if '$$' in visible:raise ValueError('DISPLAY_DELIMITER_MUST_OCCUPY_OWN_LINE')
        if display:continue
        inline+=len(re.findall(r'(?<!\\)\$',visible))
    if block or display or inline%2:raise ValueError('UNCLOSED_MATH_OR_CODE_FENCE:'+str(path))
    return inline//2,dcount//2

if __name__=='__main__':
    files=sorted(ROOT.rglob('*.md'),key=lambda x:x.relative_to(ROOT).as_posix())
    inline=display=0
    for p in files:
        i,j=check(p);inline+=i;display+=j
    print(f'M24_CANONICAL_MATH: PASS | markdown={len(files)} inline_pairs={inline} display_pairs={display} UTF8_LF_ONLY')
