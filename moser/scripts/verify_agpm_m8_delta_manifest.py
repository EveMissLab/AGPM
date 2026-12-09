"""Verify only additive AGPM-M8 files; safe in an existing private M7 tree."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
manifest_path=ROOT/'SHA256_MANIFEST_DELTA.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
if (type(manifest) is not dict or manifest.get('hash_algorithm')!='SHA-256' or
    type(manifest.get('files')) is not dict):
    raise ValueError('bad incremental M8 checksum manifest')
for path,expected in manifest['files'].items():
    target=ROOT/path
    if not target.is_file():raise RuntimeError(f'M8 incremental file missing: {path}')
    if hashlib.sha256(target.read_bytes()).hexdigest()!=expected:
        raise RuntimeError(f'M8 incremental file checksum mismatch: {path}')
print('AGPM M8 DELTA SHA256 PASSED:',len(manifest['files']),'/',len(manifest['files']))
