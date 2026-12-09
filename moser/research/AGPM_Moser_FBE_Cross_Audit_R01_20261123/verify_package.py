"""Verify every committed source byte against manifest. Pure Python standard library."""
from pathlib import Path
from hashlib import sha256
import sys
ROOT=Path(__file__).resolve().parent
manifest=ROOT/'MANIFEST.sha256'
if not manifest.is_file(): raise SystemExit('missing manifest')
lines=manifest.read_text('utf-8').splitlines()
seen=set()
for line in lines:
    if not line or line.startswith('#'):continue
    expected,path=line.split('  ',1)
    if path in seen: raise SystemExit('duplicate manifest entry: '+path)
    seen.add(path);p=ROOT/path
    if not p.is_file():raise SystemExit('missing '+path)
    got=sha256(p.read_bytes()).hexdigest()
    if expected!=got:raise SystemExit('hash mismatch: '+path)
print(f'MANIFEST PASS {len(seen)} files, valid SHA-256')
