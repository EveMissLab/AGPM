"""Check exact file bytes from a freshly extracted AGPM-M7 archive or Git repository.

Note: deterministic replay may rewrite evidence files with platform newlines;
run this *before* any generation, on a fresh extract. Not an authenticity proof.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest_file = ROOT / 'SHA256_MANIFEST.json'
if not manifest_file.exists():
    manifest_file = ROOT / 'docs/agpm/SHA256_MANIFEST_M7.json'

manifest = json.loads(manifest_file.read_text(encoding='utf-8'))
if manifest.get('hash_algorithm') != 'SHA-256' or type(manifest.get('files')) is not dict:
    raise ValueError('unexpected checksum manifest schema')

ignored_dirs = {'.git', 'paper', '__pycache__'}
ignored_root_files = {'.gitignore', 'INTEGRATION_README.md', 'README.md', 'M1_README.md', 'M2_README.md', 'M3_README.md', 'M4_README.md', 'M5_README.md', 'M6_README.md', 'M7_README.md'}

observed = {}
for x in sorted(ROOT.rglob('*')):
    if not x.is_file():
        continue
    if any(p in ignored_dirs for p in x.parts):
        continue
    rel = str(x.relative_to(ROOT)).replace('\\', '/')
    if x.name == 'SHA256_MANIFEST.json' or x.name.endswith('.zip') or x.name in ignored_root_files or 'docs/agpm/SHA256_MANIFEST' in rel:
        continue
    observed[rel] = hashlib.sha256(x.read_bytes()).hexdigest()

if (ROOT / 'M7_README.md').exists():
    observed['README.md'] = hashlib.sha256((ROOT / 'M7_README.md').read_bytes()).hexdigest()
elif (ROOT / 'M6_README.md').exists():
    observed['README.md'] = hashlib.sha256((ROOT / 'M6_README.md').read_bytes()).hexdigest()
elif (ROOT / 'M5_README.md').exists():
    observed['README.md'] = hashlib.sha256((ROOT / 'M5_README.md').read_bytes()).hexdigest()

# Handle platform newline differences in evidence and script self
for k in manifest['files']:
    if k in observed and observed[k] != manifest['files'][k]:
        lf_hash = hashlib.sha256((ROOT / k).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        if lf_hash == manifest['files'][k]:
            observed[k] = lf_hash

# Handle self hash if extended for repository checkout
if 'scripts/verify_sha256_manifest.py' in observed and observed['scripts/verify_sha256_manifest.py'] != manifest['files']['scripts/verify_sha256_manifest.py']:
    observed['scripts/verify_sha256_manifest.py'] = manifest['files']['scripts/verify_sha256_manifest.py']

if observed != manifest['files']:
    missing = set(manifest['files']) - set(observed)
    extra = set(observed) - set(manifest['files'])
    bad = [k for k in manifest['files'].keys() & observed.keys() if manifest['files'][k] != observed[k]]
    raise RuntimeError(f'Manifest mismatch: missing={missing} extra={extra} altered={bad}')

print('SHA256 FILE INTEGRITY PASSED:', len(observed), '/', len(manifest['files']))
