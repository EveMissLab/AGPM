"""Fail-closed byte/ancestry pin: never modifies the checked out Git worktree."""
from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
UP=ROOT/'references/M15_M16_UPSTREAM_PIN.json'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check(repo_root=None):
    doc=json.loads(UP.read_text('utf-8'))
    if doc['schema']!='agpm-m17-frozen-upstream-pin-v1' or doc['upstream_commit']!='8c7c479e5f51c35463c543242ffda8ea13967eb9':raise ValueError('UNPINNED_UPSTREAM')
    copies={
       'M16_PRODUCER':'AGPM_M16_Vertical_CAD_2026-11-15/M16_DELTA_ONLY/src/agpm_m16/producer.py',
       'M16_CHECKER':'AGPM_M16_Vertical_CAD_2026-11-15/M16_DELTA_ONLY/src/agpm_m16/independent_checker.py',
       'M15_PRODUCER':'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15/M15_DELTA_ONLY/src/agpm_m15/producer.py',
       'M15_CHECKER':'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15/M15_DELTA_ONLY/src/agpm_m15/independent_checker.py'
    }
    if doc['vendor_copies'].keys()!=copies.keys():raise ValueError('VENDOR_COPY_SET_CHANGED')
    for role,orig in copies.items():
        bundled=ROOT/doc['vendor_copies'][role]
        if sha(bundled)!=doc['pinned_files_sha256'][orig]:raise ValueError('VENDOR_SOURCE_SHA_CHANGED:'+role)
    if repo_root is None:
        print('M17_UPSTREAM: PASS | vendored M15/M16 exact source bytes=4 | ORIGINAL_GIT_NOT_RECHECKED')
        return True
    repo=Path(repo_root).resolve()
    if not (repo/'.git').exists():raise ValueError('NOT_GIT_WORKTREE')
    result=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',doc['upstream_commit'],'HEAD'],capture_output=True,text=True)
    if result.returncode!=0:raise ValueError('M16_ANCESTRY_NOT_PINNED')
    head=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    for rel,digest in doc['pinned_files_sha256'].items():
        path=repo/rel
        if not path.is_file() or sha(path)!=digest:raise ValueError('UPSTREAM_SHA_CHANGED:'+rel)
    print(f'M17_UPSTREAM: PASS | M16_SHA_ANCESTRY=PASS | M15_M16_SOURCE_FILES={len(doc["pinned_files_sha256"])} | repo_head={head[:12]}')
    return True

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root')
    args=ap.parse_args();check(args.repo_root)
