#!/usr/bin/env python3
"""Validate canonical UTF-8 LF Markdown source; never change the source."""
import sys
from pathlib import Path


def check(path: Path) -> dict:
    data=path.read_bytes()
    if data.startswith(b'\xef\xbb\xbf'):
        raise ValueError('BOM not allowed')
    if b'\r' in data:
        raise ValueError('CR not allowed; expected LF')
    source=data.decode('utf-8',errors='strict')
    for delimiter in ('\\(', '\\)', '\\[', '\\]'):
        if delimiter in source:
            raise ValueError('noncanonical math delimiter present: '+delimiter)
    # Math state scan outside triple-backtick fences and inline-code spans.
    state=None
    fenced=False
    singles=doubles=0
    for line in source.splitlines():
        if line.lstrip().startswith('```'):
            fenced=not fenced
            continue
        if fenced:
            continue
        i=0
        in_code=False
        while i<len(line):
            if line[i]=='`':
                in_code=not in_code
                i+=1
                continue
            if in_code:
                i+=1
                continue
            if line[i]=='$' and (i==0 or line[i-1]!='\\'):
                is_double=(i+1<len(line) and line[i+1]=='$')
                delim='$$' if is_double else '$'
                if state is None:
                    state=delim
                elif state == delim:
                    state=None
                else:
                    raise ValueError(f'delimiter nesting mismatch at line containing {line[:55]!r}')
                if is_double:
                    doubles+=1
                    i+=2
                else:
                    singles+=1
                    i+=1
            else:
                i+=1
    if fenced or state:
        raise ValueError('unterminated code fence or math delimiter')
    return {'utf8':True,'lf':True,'canonical_math_delimiters':True,
            'single_delimiter_tokens':singles,'double_delimiter_tokens':doubles,
            'lines':len(source.splitlines()),'bytes':len(data)}

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        print(arg, check(Path(arg)))
