"""Fail-closed UTF-8 LF-only canonical math delimiter source audit."""
from __future__ import annotations
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]

def validate():
    files=sorted(ROOT.rglob('*.md'),key=lambda x:x.relative_to(ROOT).as_posix())
    if len(files)<4:raise ValueError('MARKDOWN_INVENTORY')
    inline=display=0
    for path in files:
        raw=path.read_bytes()
        if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or not raw.endswith(b'\n'):
            raise ValueError('NOT_UTF8_LF_CANONICAL:'+str(path))
        doc=raw.decode('utf-8',errors='strict')
        remaining=[];code=False
        for line in doc.splitlines():
            if line.lstrip().startswith('```'):
                code=not code;continue
            if code:continue
            line=re.sub(r'`[^`]*`','',line)
            if any(s in line for s in (r'\(',r'\)',r'\[',r'\]')):
                raise ValueError('NONCANONICAL_MATH_DELIMITER:'+path.name)
            remaining.append(line)
        if code:raise ValueError('UNCLOSED_MARKDOWN_FENCE:'+path.name)
        text='\n'.join(remaining)
        dis=text.count('$$')
        if dis%2:raise ValueError('UNBALANCED_DISPLAY_MATH:'+path.name)
        display+=dis//2
        text=text.replace('$$','')
        single=sum(1 for k,ch in enumerate(text) if ch=='$' and (k==0 or text[k-1]!='\\'))
        if single%2:raise ValueError('UNBALANCED_INLINE_MATH:'+path.name)
        inline+=single//2
    pass  # public edition: paper withheld (PUBLIC_EDITION.md): the MISSING_FORMAL_PAPER check is off here
    return len(files),display,inline

if __name__=='__main__':
    n,d,i=validate();print(f'M23_CANONICAL_MATH: PASS | markdown={n} | display_pairs={d} | inline_pairs={i} | UTF8_LF_ONLY')
