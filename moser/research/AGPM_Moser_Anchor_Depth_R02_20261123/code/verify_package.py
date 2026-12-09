"""Exact hashes for committed R02 sources. No mutation, no internet."""
import hashlib
import pathlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rows=(ROOT/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines()
assert rows and all('  ' in r for r in rows)
for line in rows:
    sha,name=line.split('  ',1)
    p=ROOT/name
    assert p.is_file(), f'missing {name}'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha, f'mismatch {name}'
parent=ROOT/'parents'/'AGPM_Moser_Anchor_Depth_R01_20261123.zip'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='3ab1d45902c02f0fc74ba0aaada707fc685c470ba63288d5f99e88bcf9ac02df'
all_actual={str(p.relative_to(ROOT)).replace('\\','/') for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='MANIFEST.sha256'}
all_in_manifest={r.split('  ',1)[1] for r in rows}
assert all_actual==all_in_manifest,f'manifest difference extra={all_actual-all_in_manifest},missing={all_in_manifest-all_actual}'
print('SOURCE MANIFEST PASS:',len(rows),'files; parent hash intact')
