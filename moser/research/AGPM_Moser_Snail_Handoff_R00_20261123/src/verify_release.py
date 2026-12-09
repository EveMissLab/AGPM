"""Verify deterministic list of research source hashes (not a math proof)."""
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
manifest=ROOT/'MANIFEST.sha256'
assert manifest.exists(), 'missing MANIFEST.sha256'
n=0
for line in manifest.read_text(encoding='utf-8').splitlines():
    if not line.strip():
        continue
    digest,rel=line.split('  ',1)
    p=ROOT/rel
    assert p.is_file(), f'file missing: {rel}'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, f'file SHA-256 mismatch: {rel}'
    n+=1
for p in ROOT.rglob('*.md'):
    b=p.read_bytes()
    assert b.decode('utf-8').encode('utf-8')==b
    assert b'\r' not in b, f'non-LF Markdown: {p.name}'
print(f'OK: {n} manifest entries and UTF-8 LF Markdown checked')
