"""Read-only Git ancestry and original M15 exact-source pin verifier."""
import argparse,sys,hashlib,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
pin=json.loads((root/'M16_DELTA_ONLY/references/M15_PARENT_PIN.json').read_text('utf-8'))

def verify(repo):
    if pin['schema']!='agpm-m16-parent-m15-sha256-v1':raise ValueError('PIN_SCHEMA')
    if pin['parent_commit']!='cc696fda121b3dd6aa5a0e0fcb7b703eebb1908c':raise ValueError('PARENT_SHA_REPLACED')
    repo=Path(repo).resolve()
    if not (repo/'.git').exists():raise ValueError('GIT_WORKTREE_NOT_FOUND')
    def git(*argv):return subprocess.run(['git','-C',str(repo),*argv],capture_output=True,text=True,check=False)
    head=git('rev-parse','HEAD')
    if head.returncode or len(head.stdout.strip())!=40:raise ValueError('HEAD_UNAVAILABLE')
    if git('merge-base','--is-ancestor',pin['parent_commit'],'HEAD').returncode:
        raise ValueError('M15_PARENT_NOT_IN_ANCESTRY')
    for group,commit in pin['forbidden_lineages'].items():
        if git('merge-base','--is-ancestor',commit,'HEAD').returncode==0:
            raise ValueError('FORBIDDEN_ANCESTRY_'+group)
    for rel,digest in pin['pinned_files_sha256'].items():
        path=repo/rel
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError('M15_PIN_MISSING_OR_CHANGED_'+rel)
    print('M16_M15_PARENT: PASS | ancestor='+pin['parent_commit'][:12]+' | pinned_files='+str(len(pin['pinned_files_sha256']))+' | repo_head='+head.stdout.strip()[:12])
    return True

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root',required=True);args=ap.parse_args()
    try:verify(args.repo_root)
    except Exception as e:raise SystemExit('M16_M15_PARENT: REJECTED | '+str(e))
