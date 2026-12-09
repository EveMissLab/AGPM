"""Non-mutating source integrity and canonical mathematical delimiter validation."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
paths=[ROOT/'AGPM_Moser_FBE_Cross_Audit_R01_20261123.md',ROOT/'GEMINI_CROSS_REVIEW_HANDOFF.md',ROOT/'README.md']
for path in paths:
    raw=path.read_bytes();txt=raw.decode('utf-8',errors='strict')
    assert b'\r' not in raw and b'\0' not in raw
    assert txt.count('$$')%2==0
    assert '\\[' not in txt and '\\]' not in txt and '\\(' not in txt and '\\)' not in txt
    assert not any(ord(c)<32 and c not in '\t\n' for c in txt)
    assert raw.endswith(b'\n')
    print('PASS source',path.name,'lines=',len(txt.splitlines()),'bytes=',len(raw))
print('SOURCE_FORMAT_PASS')
