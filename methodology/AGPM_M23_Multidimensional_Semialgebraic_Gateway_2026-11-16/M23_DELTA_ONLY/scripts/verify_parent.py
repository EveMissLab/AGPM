"""Read-only byte SHA-256 and Git M22 ancestry gate. Never edits history."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,subprocess,argparse
ROOT=Path(__file__).resolve().parents[1]
PIN=json.loads((ROOT/'references/M22_PARENT_PIN.json').read_text(encoding='utf-8'))

def audit(repo):
    repo=Path(repo).resolve()
    if not repo.is_dir():raise ValueError('REPO_ROOT_MISSING')
    proc=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',PIN['parent_commit'],'HEAD'],
                        capture_output=True,text=True,check=False,timeout=30)
    if proc.returncode!=0:raise ValueError('M22_PARENT_NOT_ANCESTOR_OR_GIT_ERROR')
    head=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,check=True,timeout=30).stdout.strip()
    parent=repo/PIN['parent_package']
    if not parent.is_dir():raise ValueError('M22_PARENT_PACKAGE_MISSING')
    manifest=json.loads((parent/'SHA256_MANIFEST.json').read_text('utf-8'))
    if manifest.get('schema')!=PIN['parent_manifest_schema'] or len(manifest.get('files',[]))!=PIN['original_m22_manifest_file_count']:
        raise ValueError('M22_PARENT_MANIFEST_SCHEMA_OR_COUNT')
    indexed={e['path']:e for e in manifest['files']}
    for row in PIN['parent_files']:
        rel=row['path']; raw=(parent/rel).read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256'] or indexed.get(rel)!=row:
            raise ValueError('M22_PARENT_SHA_MISMATCH:'+rel)
    return {'parent_ancestor':True,'pinned_files':len(PIN['parent_files']),'head':head,
            'parent':PIN['parent_commit']}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root',required=True);args=ap.parse_args()
    d=audit(args.repo_root)
    print('M23_M22_PARENT: PASS | ancestor='+d['parent'][:12]+' | pinned_files='+str(d['pinned_files'])+' | local_head='+d['head'][:12])
