"""Strict M9 incremental SHA-256 consistency audit; no networking or Git calls.

A hash manifest is NOT an identity signature or mathematical proof.
"""
from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1].resolve()
FILES={
  'M9_README.md',
  'run_m9_windows_local.bat',
  'run_m9_posix_local.sh',
  'src/eml_t2a/agpm/m9_mixed.py',
  'src/eml_t2a/agpm/m9_checker.py',
  'tests/test_agpm_m9.py',
  'scripts/run_agpm_m9.py',
  'scripts/verify_agpm_m9_bundle.py',
  'scripts/verify_agpm_m9_delta_manifest.py',
  'docs/agpm/AGPM_M9_EXECUTABLE_CONTRACT.md',
  'docs/agpm/AGPM_M9_VALIDATION_REPORT.md',
  'evidence/AGPM_M9_REFERENCE_REPLAY.json',
  'evidence/AGPM_M9_LOCAL_VALIDATION_SUMMARY.json',
}

def verify():
    m=json.loads((ROOT/'SHA256_MANIFEST_M9_DELTA.json').read_text(encoding='utf-8'))
    if type(m) is not dict or set(m)!={'scope','hash_algorithm','files'}:
        raise ValueError('M9 incremental manifest schema invalid')
    if m['scope']!='AGPM-M9 additive files; this manifest excluded' or m['hash_algorithm']!='SHA-256':
        raise ValueError('unexpected M9 manifest scope')
    actual=m['files']
    if type(actual) is not dict or set(actual)!=FILES:
        raise ValueError('M9 manifest missing/extra files')
    for name,expected in sorted(actual.items()):
        p=(ROOT/name).resolve()
        if not p.is_file() or not p.is_relative_to(ROOT):
            raise ValueError('unsafe or absent M9 file '+name)
        if type(expected) is not str or len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected):
            raise ValueError('bad hash format: '+name)
        found=hashlib.sha256(p.read_bytes()).hexdigest()
        if found!=expected:raise ValueError(f'AGPM M9 SHA mismatch: {name}')
    print(f'AGPM M9 DELTA SHA256 PASSED: {len(FILES)} / {len(FILES)}')
    return True

if __name__=='__main__':
    try:verify()
    except Exception as exc:print('AGPM M9 DELTA SHA256 FAILED:',exc);sys.exit(1)
