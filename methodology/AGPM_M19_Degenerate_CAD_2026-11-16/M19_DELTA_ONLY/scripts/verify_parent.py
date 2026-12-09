"""Read-only M18 SHA256, original fixture, ancestry and vendor validation."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT.parent
PIN=ROOT/'references/M18_PARENT_SHA256_PIN.json'
COMMIT='9c428d4c0c105c6987249c711b0d3b6c851d116c'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check(repo_root=None):
    p=json.loads(PIN.read_text('utf8'))
    if p['schema']!='agpm-m19-m18-parent-pin-v1' or p['parent_commit']!=COMMIT:
        raise ValueError('WRONG_M18_ANCESTRY_CONTRACT')
    if len(p['upstream_original_fixtures_sha256'])!=41:
        raise ValueError('M18_ORIGINAL_SOURCE_COUNT_BAD')
    for original,local in p['vendored_source_paths'].items():
        if sha(PACKAGE/local)!=p['upstream_sha256'][original]:
            raise ValueError('BYTE_MISMATCH_IN_VENDORED_M18_SOURCE '+local)
    for original,local in p['reference_evidence_paths'].items():
        if sha(PACKAGE/local)!=p['upstream_sha256'][original]:
            raise ValueError('BYTE_MISMATCH_IN_M18_EVIDENCE '+local)
    for name,digest in p['upstream_original_fixtures_sha256'].items():
        if sha(ROOT/'fixtures/m18_sources'/name)!=digest:
            raise ValueError('CHANGED_M18_SOURCE_FIXTURE '+name)
    if repo_root is None:
        print('M19_M18_PARENT: PASS | vendored M18 source bytes=PASS | original fixtures=41 | original Git ancestry=NOT_RECHECKED')
        return True
    repo=Path(repo_root).resolve()
    base=['git','-C',str(repo)]
    cmd=subprocess.run(base+['rev-parse','--is-inside-work-tree'],capture_output=True,text=True)
    if cmd.returncode or cmd.stdout.strip()!='true':raise ValueError('REPO_NOT_GIT_WORKTREE')
    ancestor=subprocess.run(base+['merge-base','--is-ancestor',COMMIT,'HEAD'],capture_output=True,text=True)
    if ancestor.returncode:raise ValueError('M18_PARENT_IS_NOT_AN_ANCESTOR')
    head=subprocess.run(base+['rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    up='AGPM_M18_Quadratic_Fiber_CAD_2026-11-16'
    for file,digest in p['upstream_sha256'].items():
        if not (repo/up/file).is_file() or sha(repo/up/file)!=digest:
            raise ValueError('M18_SOURCE_PIN_MISMATCH '+file)
    for name,digest in p['upstream_original_fixtures_sha256'].items():
        if not (repo/up/'M18_DELTA_ONLY/fixtures'/name).is_file() or sha(repo/up/'M18_DELTA_ONLY/fixtures'/name)!=digest:
            raise ValueError('M18_ORIGINAL_FIXTURE_PIN_MISMATCH '+name)
    print(f'M19_M18_PARENT: PASS | M18_SHA_ANCESTRY=PASS | M18_PINNED_FILES={len(p["upstream_sha256"])} | FIXTURES=41 | repo_head={head[:12]}')
    return True
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root');args=parser.parse_args()
    check(args.repo_root)
