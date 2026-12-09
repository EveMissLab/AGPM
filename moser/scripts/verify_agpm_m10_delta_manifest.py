"""Check the 14 additive M10 files; manifest itself is self-excluded.

SHA-256 is integrity, not authenticity or proof correctness.
"""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={
 'src/eml_t2a/agpm/m10_tree.py',
 'src/eml_t2a/agpm/m10_checker.py',
 'tests/test_agpm_m10.py',
 'scripts/run_agpm_m10.py',
 'scripts/verify_agpm_m10_bundle.py',
 'scripts/profile_agpm_m10.py',
 'scripts/verify_agpm_m10_delta_manifest.py',
 'docs/agpm/AGPM_M10_EXECUTABLE_CONTRACT.md',
 'docs/agpm/AGPM_M10_VALIDATION_REPORT.md',
 'evidence/AGPM_M10_REFERENCE_REPLAY.json',
 'evidence/AGPM_M10_LOCAL_VALIDATION_SUMMARY.json',
 'run_m10_windows_local.bat',
 'run_m10_posix_local.sh',
 'M10_README.md',
}

def verify():
    obj=json.loads((ROOT/'SHA256_MANIFEST_M10_DELTA.json').read_text(encoding='utf-8'))
    if type(obj) is not dict or set(obj)!={'schema','excluded_manifest','files'} or \
       obj['schema']!='agpm-m10-sha256-delta-v1' or \
       obj['excluded_manifest']!='SHA256_MANIFEST_M10_DELTA.json' or \
       type(obj['files']) is not list:
        raise ValueError('bad delta manifest')
    files=obj['files']
    if len(files)!=len(EXPECTED) or {r.get('path') for r in files if type(r) is dict}!=EXPECTED:
        raise ValueError('M10 manifest file set mismatch')
    for entry in files:
        if type(entry) is not dict or set(entry)!={'path','sha256'}:
            raise ValueError('M10 manifest entry malformed')
        p=ROOT/entry['path']
        if p.is_symlink() or not p.is_file() or p.resolve().is_relative_to(ROOT.resolve()) is not True:
            raise ValueError('M10 path not a normal in-root file: '+entry['path'])
        actual=hashlib.sha256(p.read_bytes()).hexdigest()
        if actual!=entry['sha256']:
            raise ValueError('M10 SHA256 mismatch: '+entry['path'])
    print(f'AGPM M10 DELTA SHA256 PASSED: {len(files)} / {len(files)}')
    return len(files)
if __name__=='__main__':
    try:verify()
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print('AGPM M10 DELTA SHA256 FAILED:',exc,file=sys.stderr)
        sys.exit(1)
