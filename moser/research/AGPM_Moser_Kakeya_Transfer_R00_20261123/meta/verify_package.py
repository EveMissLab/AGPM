from pathlib import Path
from hashlib import sha256
import sys

root=Path(__file__).resolve().parent.parent
manifest=root/'meta'/'SHA256SUMS.txt'
assert manifest.exists()
count=0
for line in manifest.read_text(encoding='utf-8').splitlines():
    if not line.strip(): continue
    h,rel=line.split('  ',1)
    p=(root/rel)
    assert p.is_file(),f'Missing {rel}'
    assert sha256(p.read_bytes()).hexdigest()==h,f'Mismatch {rel}'
    count+=1
md=(root/'research'/'AGPM_Moser_Kakeya_Method_Transfer_R00_20261123.md').read_bytes()
assert not b'\r' in md
s=md.decode('utf-8')
assert r'\(' not in s and r'\)' not in s and r'\[' not in s and r'\]' not in s
# Test canonical delimiter pairs outside code fences. Not a LaTeX parser.
block=False; inline=False; in_fence=False
for line in s.splitlines():
    if line.strip().startswith('```'):
        in_fence=not in_fence; continue
    if in_fence: continue
    i=0
    while i<len(line):
        if line[i]=='\\' and i+1<len(line) and line[i+1]=='$': i+=2;continue
        if line[i]!='$':i+=1;continue
        n=2 if i+1<len(line) and line[i+1]=='$' else 1
        if n==2:
            assert not inline
            block=not block
        else:
            assert not block
            inline=not inline
        i+=n
assert not inline and not block and not in_fence
print(f'OK: {count} SHA256 source checks; canonical UTF-8 LF Markdown validated')
