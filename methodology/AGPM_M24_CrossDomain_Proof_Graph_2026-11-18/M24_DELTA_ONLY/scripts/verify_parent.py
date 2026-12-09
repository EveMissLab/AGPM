"""Pinned parent source bytes and Git ancestry; never writes to Git."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PIN=json.loads((ROOT/'references/M23_VERIFIED_PARENT_PIN.json').read_text('utf-8'))
M22='AGPM_M22_Algebraic_Factor_Normalized_CAD_2026-11-16'
M23='AGPM_M23_Multidimensional_Semialgebraic_Gateway_2026-11-16'

def check(repo_root=None):
    if PIN['schema']!='agpm-m24-parent-sha-pin-v1' or PIN['parent_commit']!='8154257dc567b3ca9f8195c2afa4c8a699ec0416':
        raise ValueError('WRONG_PARENT_PIN_SCHEMA')
    repo=Path(repo_root).resolve() if repo_root else None
    if repo is not None:
        if not repo.is_dir():raise ValueError('PARENT_REPO_MISSING')
        for c in (PIN['parent_commit'],PIN['m22_ancestor']):
            r=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',c,'HEAD'],capture_output=True,timeout=25)
            if r.returncode!=0:raise ValueError('UNPINNED_GIT_ANCESTRY:'+c)
        for pkg,n in ((M22,PIN['m22_original_manifest_count']),
                      (M23,PIN['m23_original_manifest_count'])):
            ref=json.loads((repo/pkg/'SHA256_MANIFEST.json').read_bytes().decode('utf-8'))
            if type(ref['files']) is not list or len(ref['files'])!=n:
                raise ValueError('PARENT_MANIFEST_FILE_COUNT_CHANGED')
    for row in PIN['vendor_files']:
        name=row['vendor_path'];from_parent=row['parent_path']
        if Path(name).is_absolute() or '..' in Path(name).parts or Path(from_parent).is_absolute() or '..' in Path(from_parent).parts:
            raise ValueError('UNSAFE_PIN_PATH')
        data=(ROOT/name).read_bytes()
        if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
            raise ValueError('VENDOR_BYTES_MUTATED:'+name)
        if repo is not None:
            orig=(repo/from_parent).read_bytes()
            if orig!=data:raise ValueError('PARENT_VENDOR_NOT_BYTE_IDENTICAL:'+name)
    return len(PIN['vendor_files']),repo is not None

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default=None);args=p.parse_args()
    n,ancestry=check(args.repo_root)
    print(f'M24_M23_UPSTREAM: PASS | ancestor={PIN["parent_commit"][:12]} | vendor_files={n} | git_ancestry={str(ancestry).lower()} | no_write=true')
