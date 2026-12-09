"""Fail-closed SHA-256 + M19 ancestor check; never modifies parent checkout."""
from __future__ import annotations
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
PIN=ROOT/'references/M19_ORIGINAL_SOURCE_PIN.json'

def check(root):
    manifest=json.loads(PIN.read_bytes());parent=manifest['parent_commit'];base=manifest['parent_subdir']
    if root is None:
        return 'M20_M19_UPSTREAM: PRELOCAL_PIN_AVAILABLE | local_parent_NOT_RECHECKED'
    repo=Path(root)
    if not (repo/'.git').exists():raise ValueError('NOT_GIT_WORKTREE')
    cmd=['git','-C',str(repo),'merge-base','--is-ancestor',parent,'HEAD']
    proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    if proc.returncode!=0:raise ValueError('M19_ANCESTRY_NOT_FOUND')
    for f in manifest['files']:
        path=f['path']
        if not isinstance(path,str) or path.startswith('/') or '..' in Path(path).parts or '\\' in path:raise ValueError('UNSAFE_PARENT_PATH')
        p=repo/base/path
        raw=p.read_bytes()
        if len(raw)!=f['bytes'] or hashlib.sha256(raw).hexdigest()!=f['sha256']:
            raise ValueError('M19_SOURCE_BYTES_CHANGED: '+path)
    h=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    return f'M20_M19_UPSTREAM: PASS | ancestor={parent[:12]} | pinned_files={len(manifest["files"])} | local_head={h[:12]}'

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default=None)
    args=p.parse_args()
    print(check(args.repo_root))
