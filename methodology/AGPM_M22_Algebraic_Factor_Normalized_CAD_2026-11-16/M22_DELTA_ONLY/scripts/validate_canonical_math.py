"""Validate the canonical UTF-8 Markdown mathematical delimiter grammar.

One canonical form is allowed: $inline$ and $$display$$. Exact manuscript
bytes are read, never round-tripped through Unicode-math conversions.
"""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
PAPER=ROOT/'paper/AGPM_M22_高次代數基底泛型共同因子與統一次結果式證書_正式UTF8.md'

def validate(path=PAPER):
    raw=Path(path).read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('INVALID_UTF8_LF')
    s=raw.decode('utf-8')
    if not s.endswith('\n'):raise ValueError('FINAL_NEWLINE_MISSING')
    display=False;fence=False;displays=0;inlines=0
    for lineno,line in enumerate(s.splitlines(),1):
        if line.lstrip().startswith('```'):
            if display:raise ValueError('DISPLAY_MATH_INTERRUPTED_BY_CODE')
            fence=not fence;continue
        if fence:continue
        # Remove inline backtick literals before inspecting mathematical source.
        line=re.sub(r'`[^`]*`','',line)
        if re.search(r'\\(?:\(|\)|\[|\])',line):raise ValueError('NONCANONICAL_DELIMITER')
        i=0;inline=False
        while i<len(line):
            if line[i]=='\\' and i+1<len(line):i+=2;continue
            if line[i]=='$':
                if i+1<len(line) and line[i+1]=='$':
                    if inline:raise ValueError('DISPLAY_INSIDE_INLINE')
                    display=not display
                    if not display:displays+=1
                    i+=2;continue
                if display:raise ValueError('INLINE_DELIMITER_INSIDE_DISPLAY')
                inline=not inline
                if not inline:inlines+=1
            i+=1
        if inline:raise ValueError(f'UNCLOSED_INLINE_AT_{lineno}')
    if display or fence:raise ValueError('UNCLOSED_DISPLAY_OR_FENCE')
    if displays<5 or inlines<5:raise ValueError('UNEXPECTEDLY_LITTLE_MATH')
    return displays,inlines
if __name__=='__main__':
    if not PAPER.is_file():  # public edition: paper withheld (PUBLIC_EDITION.md)
        print('M22_CANONICAL_MATH: SKIPPED | public edition: paper withheld');raise SystemExit(0)
    display,inline=validate()
    print(f'M22_CANONICAL_MATH: PASS | display_pairs={display} | inline_pairs={inline} | UTF8_LF_ONLY')
