"""Read-only strict M13 commit and source-byte pin. Never creates a branch."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

DELTA=Path(__file__).resolve().parents[1]
PIN=DELTA/'references'/'M13_UPSTREAM_PIN.json'


def git(root,*args,allow_fail=False):
    res=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True,encoding='utf-8',errors='replace',check=False)
    if not allow_fail and res.returncode!=0:
        raise ValueError('GIT_FAILED:'+str(args)+':'+res.stderr[:500])
    return res


def run(root):
    root=Path(root).resolve()
    pin=json.loads(PIN.read_text('utf-8'))
    if pin.get('schema')!='agpm-m14-m13-source-pin-v1':raise ValueError('PIN_SCHEMA')
    if not (root/'.git').exists():
        # Git worktrees use a .git file rather than a directory, both are acceptable.
        raise ValueError('GIT_WORKTREE_REQUIRED')
    for expected in (pin['parent_commit'],pin['parent_of_m13']):
        if git(root,'merge-base','--is-ancestor',expected,'HEAD',allow_fail=True).returncode!=0:
            raise ValueError('REQUIRED_M13_OR_M12_ANCESTRY_MISSING:'+expected)
    for key,bad in pin['forbidden_ancestor_commits'].items():
        candidate=git(root,'rev-parse','--verify',bad+'^{commit}',allow_fail=True)
        if candidate.returncode==0 and git(root,'merge-base','--is-ancestor',bad,'HEAD',allow_fail=True).returncode==0:
            raise ValueError('FORBIDDEN_ANCESTRY:'+key)
    for path,sha in pin['pinned_files_sha256'].items():
        p=root/path
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
            raise ValueError('M13_ORIGINAL_BYTES_MISMATCH:'+path)
    head=git(root,'rev-parse','HEAD').stdout.strip()
    print(f'M14_M13_UPSTREAM: PASS | M13_SHA_ANCESTRY=PASS | M12_SHA_ANCESTRY=PASS | M13_SOURCE_FILES={len(pin["pinned_files_sha256"])} | local_head={head[:12]} | RH=false')
    return True
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root',required=True)
    args=parser.parse_args();run(args.repo_root)
