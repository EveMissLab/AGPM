"""M27 patched GitHub ancestor and exact 43 vendored source pins."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M27_DIR='AGPM_M27_Incremental_Proof_Recertification_2026-11-18'

def run(repo=None):
    j=json.loads((ROOT/'references/M27_PARENT_SHA256_PIN.json').read_text('utf-8'))
    if set(j)!={'schema','parent_commit','original_m26_parent','files','windows_test_patch'}:raise ValueError('PIN_SCHEMA')
    if j['parent_commit']!='ebf6050e23c66a68442abcf76f1f8298049f68d3' or len(j['files'])!=43:raise ValueError('PARENT_COMMIT_OR_INVENTORY')
    for entry in j['files']:
        p=ROOT/entry['bundle_path'];raw=p.read_bytes()
        if len(raw)!=entry['bytes'] or hashlib.sha256(raw).hexdigest()!=entry['sha256']:raise ValueError('BUNDLE_VENDOR_DRIFT:'+entry['bundle_path'])
    if repo:
        r=Path(repo)
        res=subprocess.run(['git','-C',str(r),'merge-base','--is-ancestor',j['parent_commit'],'HEAD'],capture_output=True)
        if res.returncode:raise ValueError('M27_PATCHED_COMMIT_NOT_IN_GIT_ANCESTRY')
        for entry in j['files']+[j['windows_test_patch']]:
            p=r/M27_DIR/entry['repo_path']
            if not p.exists():raise ValueError('PARENT_FILE_ABSENT:'+str(p))
            b=p.read_bytes()
            if len(b)!=entry['bytes'] or hashlib.sha256(b).hexdigest()!=entry['sha256']:
                raise ValueError('M27_PATCHED_PARENT_FILE_DRIFT:'+str(p))
    print(f'M28_M27_UPSTREAM: PASS | ancestor={j["parent_commit"][:12]} | pinned_vendor=43 | patched_test=1 | git_ancestry={bool(repo)} | source_read_only=true')
    return True
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default=None)
    run(p.parse_args().repo_root)
