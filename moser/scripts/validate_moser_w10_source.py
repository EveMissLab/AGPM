"""W10 canonical Markdown is strict UTF-8 and uses dollar-only math delimiters."""
from __future__ import annotations
from pathlib import Path
import hashlib,re
ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'docs/agpm/AGPM_MOSER_W10_FORMAL_SOURCE_2026-11-16.md'

def validate():
    raw=FILE.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or b'\x00' in raw:
        raise ValueError('noncanonical UTF-8/LF bytes')
    text=raw.decode('utf-8',errors='strict')
    if text.encode('utf-8')!=raw:raise ValueError('round-trip encoding differed')
    if '\\(' in text or '\\)' in text or '\\[' in text or '\\]' in text:
        raise ValueError('noncanonical math delimiters')
    # Parser accounts for only canonical $ and $$ math delimiters and optional
    # backslash escapes. It does not rewrite any mathematical source bytes.
    in_math=False;start='';blocks=0;inline=0;i=0
    while i<len(text):
        if text[i]=='\\' and i+1<len(text) and text[i+1]=='$':
            i+=2;continue
        if text[i]=='$':
            delim='$$' if text[i:i+2]=='$$' else '$'
            if not in_math:
                in_math=True;start=delim
            else:
                if delim!=start:raise ValueError('unmatched mathematical delimiter')
                in_math=False
                if delim=='$$':blocks+=1
                else:inline+=1
            i+=len(delim);continue
        i+=1
    if in_math or blocks<5 or inline<5:raise ValueError('unclosed delimiter / too few math expressions')
    if 'W10' not in text or '57/65536' not in text:raise ValueError('missing canonical text')
    print('SOURCE: PASS | strict UTF-8 canonical dollar delimiters | bytes='+str(len(raw))+' | displays='+str(blocks)+' | inline='+str(inline))
    return {'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'display_blocks':blocks,'inline_math':inline}

if __name__=='__main__':validate()
