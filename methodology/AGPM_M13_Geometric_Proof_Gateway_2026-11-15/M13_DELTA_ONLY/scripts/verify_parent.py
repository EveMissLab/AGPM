"""Fail-closed optional local Git ancestor and original source-pin check."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--repo-root',required=True)
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
ref=json.loads((root/'references'/'M12_UPSTREAM_PIN.json').read_text('utf-8'))
repo=Path(a.repo_root).resolve()
if not repo.is_dir():raise SystemExit('PARENT_REPOSITORY_NOT_FOUND')
for path,digest in ref['pinned_files'].items():
    f=(repo/path).resolve()
    if not f.is_relative_to(repo):raise SystemExit('PATH_ESCAPE')
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
        raise SystemExit('PARENT_SOURCE_SHA256_FAIL: '+path)
try:
    r=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',ref['source_commit'],'HEAD'],
                    stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,check=False)
    if r.returncode!=0:raise SystemExit('M12_SOURCE_COMMIT_NOT_ANCESTOR_OF_HEAD')
    h=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],check=True,
                    capture_output=True,text=True,timeout=20).stdout.strip()
except (OSError,subprocess.SubprocessError) as e:raise SystemExit('GIT_PARENT_NOT_RECHECKED: '+str(e))
print('M13_UPSTREAM: PASS | M12_ANCHOR_ANCESTRY=PASS | 3 SHA256 files=PASS | local_head='+h[:12])
