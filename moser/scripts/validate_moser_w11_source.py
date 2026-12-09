"""Strict UTF-8 and canonical dollar-only mathematical delimiter audit (no rewrites)."""
from __future__ import annotations
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'docs/agpm/AGPM_MOSER_W11_FORMAL_SOURCE_2026-11-16.md'


def validate():
    raw=FILE.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or b'\x00' in raw:
        raise ValueError('noncanonical UTF-8/LF/BOM')
    text=raw.decode('utf8',errors='strict')
    if text.encode('utf8')!=raw:raise ValueError('round trip bytes changed')
    if '\\(' in text or '\\)' in text or '\\[' in text or '\\]' in text:
        raise ValueError('noncanonical math delimiters found')
    in_math=False;opening=None;display=inline=0;i=0
    while i<len(text):
        if text[i]=='\\' and i+1<len(text) and text[i+1]=='$':
            i+=2;continue
        if text[i]=='$':
            mark='$$' if text[i:i+2]=='$$' else '$'
            if not in_math:in_math=True;opening=mark
            else:
                if opening!=mark:raise ValueError('mixed/unmatched math delimiter')
                in_math=False
                if mark=='$$':display+=1
                else:inline+=1
            i+=len(mark);continue
        i+=1
    if in_math or display<10 or inline<10:raise ValueError('unclosed/inadequate math source')
    for term in ('W11','61 個','87/65536','AGPM-M15','非通用'):
        if term not in text:raise ValueError('missing canonical source identity: '+term)
    result={'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'displays':display,'inline':inline}
    print('SOURCE: PASS | strict UTF-8 canonical dollar delimiters | bytes='+str(len(raw))+
          ' | displays='+str(display)+' | inline='+str(inline))
    return result

if __name__=='__main__':validate()
