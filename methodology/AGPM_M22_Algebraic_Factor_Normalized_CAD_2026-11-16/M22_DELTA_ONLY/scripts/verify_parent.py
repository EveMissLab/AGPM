"""Fail-closed SHA-256 check of pinned, patched M21 parent and Git ancestry."""
from __future__ import annotations
from pathlib import Path
import argparse,subprocess,json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
PIN=json.loads((ROOT/'references/M21_PARENT_PIN.json').read_text('utf-8'))

def sha(raw):return hashlib.sha256(raw).hexdigest()

def run(repo_root=None):
    if PIN['parent_commit']!='1342e2f8bd64ec1204bda515d2141c411507e712':raise ValueError('BAD_PARENT_SHA')
    n=0
    for path,expected in PIN['vendor_files_sha256'].items():
        raw=(ROOT/'vendor'/path).read_bytes()
        if sha(raw)!=expected:raise ValueError('VENDORED_M21_SHA_CHANGED: '+path)
        n+=1
    if repo_root is None:return {'vendor_source_pinned':n,'git_status':'NOT_REPLAYED'}
    repo=Path(repo_root).resolve()
    if not (repo/'.git').exists() and not (repo/'.git').is_file():raise ValueError('NOT_A_GIT_WORKTREE')
    git=['git','-C',str(repo)]
    proc=subprocess.run(git+['merge-base','--is-ancestor',PIN['parent_commit'],'HEAD'],capture_output=True,text=True)
    if proc.returncode!=0:raise ValueError('M21_NOT_GIT_ANCESTOR')
    home=repo/'AGPM_M21_Algebraic_Higher_Fiber_CAD_2026-11-16'
    for rel,expected in PIN['parent_worktree_sha256'].items():
        if sha((home/rel).read_bytes())!=expected:raise ValueError('M21_PARENT_FILE_CHANGED: '+rel)
    head=subprocess.run(git+['rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    return {'vendor_source_pinned':n,'parent_worktree_pinned':len(PIN['parent_worktree_sha256']),
            'git_status':'M21_SHA_ANCESTOR_PASS','repo_head':head}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default=None);a=p.parse_args()
    r=run(a.repo_root)
    print('M22_M21_UPSTREAM: PASS | vendor_files='+str(r['vendor_source_pinned'])+' | '+r['git_status']+
          (' | parent_files='+str(r['parent_worktree_pinned'])+' | head='+r['repo_head'][:12] if a.repo_root else ' | Windows parent replay=PENDING'))
