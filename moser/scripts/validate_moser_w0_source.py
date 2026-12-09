"""Validate formal UTF-8 Markdown source and its one canonical math delimiter family."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"docs/agpm/AGPM_MOSER_W0_FORMAL_SOURCE_2026-11-15.md"


def validate(path: Path):
    raw=path.read_bytes()
    text=raw.decode("utf-8",errors="strict")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("UTF-8 BOM forbidden")
    if any(ord(c)<32 and c not in "\n\t\r" for c in text):
        raise ValueError("illegal control character in canonical source")
    if "\\(" in text or "\\)" in text or "\\[" in text or "\\]" in text:
        raise ValueError("noncanonical LaTeX math delimiter found")
    math_state=None;code_fence=None
    for number,line in enumerate(text.splitlines(),start=1):
        stripped=line.strip()
        if stripped.startswith("```"):
            if code_fence is None: code_fence="```"
            else:code_fence=None
            continue
        if code_fence is not None:continue
        i=0
        while i<len(line):
            if line[i]!="$" or (i>0 and line[i-1]=="\\"):
                i+=1;continue
            delim="$$" if line.startswith("$$",i) else "$"
            if math_state is None:math_state=delim
            elif math_state==delim:math_state=None
            else:raise ValueError(f"mixed/unclosed math delimiters at line {number}")
            i+=len(delim)
        if math_state=="$":
            raise ValueError(f"inline math must close on its line {number}")
    if math_state is not None or code_fence is not None:
        raise ValueError("unclosed math or code fence")
    return len(raw),text.count("$$")//2

if __name__=="__main__":
    try:
        count,displays=validate(SOURCE)
        print(f"SOURCE: PASS | UTF-8 canonical delimiters | bytes={count} | display_blocks={displays}")
    except (ValueError,UnicodeError,OSError) as exc:
        print("SOURCE: FAIL | "+str(exc),file=sys.stderr)
        raise SystemExit(2)
