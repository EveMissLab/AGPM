"""Read-only M14 SHA and ancestry check. GitHub access is not required."""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'M15_DELTA_ONLY'
def run(repo):
    pin=json.loads((D/'references'/'M14_UPSTREAM_PIN.json').read_text('utf-8'))
    if pin['schema']!='agpm-m15-m14-source-pin-v1':raise ValueError('M14_REF_SCHEMA')
    repo=Path(repo).resolve()
    if not (repo/'.git').exists():
        raise ValueError('EXPECTED_GIT_WORKTREE')
    def cmd(*args):return subprocess.run(['git','-C',str(repo),*args],capture_output=True,text=True,check=False)
    parent=pin['parent_commit'];cur=cmd('rev-parse','HEAD')
    if cur.returncode or len(cur.stdout.strip())!=40:raise ValueError('GIT_HEAD_UNAVAILABLE')
    if cmd('merge-base','--is-ancestor',parent,'HEAD').returncode!=0:raise ValueError('M14_NOT_IN_ANCESTRY')
    for group,commit in pin['forbidden_ancestors'].items():
        if cmd('merge-base','--is-ancestor',commit,'HEAD').returncode==0:raise ValueError('CONTAMINATED_WITH_'+group)
    files=pin['pinned_files_sha256']
    for relative,expected in files.items():
        name=repo/relative
        if not name.is_file():raise ValueError('M14_MISSING_'+relative)
        if hashlib.sha256(name.read_bytes()).hexdigest()!=expected:raise ValueError('M14_SHA_MISMATCH_'+relative)
    originals=pin['pinned_original_fixtures_sha256']
    for rel,expected in originals.items():
        target=repo/rel
        if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest()!=expected:raise ValueError('M14_FIXTURE_SHA_MISMATCH_'+rel)
    print('M15_M14_PARENT: PASS | M14_ANCESTRY=PASS | pinned source bytes='+str(len(files))+' | M14 original fixture bytes='+str(len(originals))+' | repo_head='+cur.stdout.strip()[:12])
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root',required=True)
    args=parser.parse_args()
    try:run(args.repo_root)
    except Exception as e:raise SystemExit('M15_M14_PARENT: REJECTED | '+str(e))
