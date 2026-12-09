"""Read-only M17 ancestry and exact 10-path source-pinning gate."""
from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PIN=ROOT/'references/M17_PARENT_PIN.json'
VENDOR=ROOT/'src/agpm_m18/_m16_checker_ref.py'

def sha(data):return hashlib.sha256(data).hexdigest()
def run(repo_root=None):
    pin=json.loads(PIN.read_text('utf8'))
    if pin['schema']!='agpm-m18-m17-parent-sha256-v1' or pin['upstream_commit']!='d8072d78fc42c246f0e6783a4375d5195cbba778':
        raise ValueError('UPSTREAM_CONTRACT_CHANGED')
    if sha(VENDOR.read_bytes())!=pin['vendored_lowlevel_sha256']:
        raise ValueError('VENDORED_M16_CHECKER_TAMPERED')
    copy_key='AGPM_M17_Algebraic_Section_CAD_2026-11-16/M17_DELTA_ONLY/src/agpm_m17/_m16_checker_ref.py'
    if pin['pinned'][copy_key]!=pin['vendored_lowlevel_sha256']:
        raise ValueError('M16_VENDOR_NOT_IDENTICAL_TO_M17')
    if repo_root is None:
        print('M18_M17_PARENT: PASS | vendor SHA256=PASS | original M17 ancestry and 10 source files=NOT_RECHECKED')
        return True
    repo=Path(repo_root).resolve()
    cmd=['git','-C',str(repo)]
    ok=subprocess.run(cmd+['rev-parse','--is-inside-work-tree'],capture_output=True,text=True)
    if ok.returncode!=0 or ok.stdout.strip()!='true':raise ValueError('NOT_A_GIT_WORKTREE')
    ancestor=subprocess.run(cmd+['merge-base','--is-ancestor',pin['upstream_commit'],'HEAD'],capture_output=True,text=True)
    if ancestor.returncode!=0:raise ValueError('M17_COMMIT_NOT_AN_ANCESTOR')
    head=subprocess.run(cmd+['rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    for rel,expected in pin['pinned'].items():
        path=repo/rel
        if not path.is_file() or sha(path.read_bytes())!=expected:
            raise ValueError('M17_UPSTREAM_BYTES_NOT_MATCHING: '+rel)
    bridge=json.loads((ROOT/'references/M17_BRIDGE_SNAPSHOT.json').read_text('utf8'))
    old='AGPM_M17_Algebraic_Section_CAD_2026-11-16/M17_DELTA_ONLY/evidence/M17_REFERENCE_RECEIPTS.json'
    if bridge['m17_evidence_sha256']!=pin['pinned'][old]:raise ValueError('M17_BRIDGE_NOT_ANCESTRY_PINNED')
    print(f'M18_M17_PARENT: PASS | ancestor={pin["upstream_commit"][:12]} | pinned M17 source files={len(pin["pinned"])} | repo_head={head[:12]} | Moser and RH untouched by checker')
    return True

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root');args=parser.parse_args()
    run(args.repo_root)
