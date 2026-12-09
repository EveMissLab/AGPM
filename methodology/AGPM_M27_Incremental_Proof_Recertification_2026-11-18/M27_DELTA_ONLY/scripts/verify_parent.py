"""Verify the 39 byte-identical vendored M26 verifier/source files and Git ancestry.

Never modifies the repository or vendor copies. Optional --repo-root checks the
actual pinned Git ancestor files, not just our packaged vendor.
"""
from __future__ import annotations
import argparse,subprocess,json,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT.parent
PARENT='dd59a03e62b0abeef12d71e389a4c4b92a2e69c4'
PARENT_DIR='AGPM_M26_Obligation_Proof_Core_2026-11-18'
TRUST_EPOCH='152dd9e5c27a15eff71955c731ec6c438cf6e653a0acca5042161e4a5eeec07c'

def check(repo_root=None):
    j=json.loads((ROOT/'references/M26_PARENT_SHA256_PIN.json').read_text('utf8'))
    if (type(j) is not dict or set(j)!={'schema','parent_commit','files'}
        or j['schema']!='agpm-m27-m26-byte-pin-v1' or j['parent_commit']!=PARENT
        or type(j['files']) is not list or len(j['files'])!=39):
        raise ValueError('M26_PARENT_PIN_METADATA_MISMATCH')
    tracked=set();labels=[]
    for e in j['files']:
        if type(e) is not dict or set(e)!={'parent_path','vendor_path','bytes','sha256'}:
            raise ValueError('BAD_M26_PARENT_PIN_ENTRY')
        dst=e['vendor_path'];src=e['parent_path']
        if (type(dst) is not str or type(src) is not str or not re.fullmatch(r'vendor/agpm_m(?:13|15|20|21|22|23|24|25|26)/[A-Za-z0-9_]+\.py',dst)
            or '..' in src or not src.startswith('M26_DELTA_ONLY/') or dst in tracked):
            raise ValueError('PARENT_PIN_ESCAPING_PATH_OR_DUPLICATE')
        tracked.add(dst)
        content=(ROOT/dst).read_bytes()
        if len(content)!=e['bytes'] or hashlib.sha256(content).hexdigest()!=e['sha256']:
            raise ValueError('M26_VENDORED_SHA_MISMATCH:'+dst)
        if repo_root is not None:
            actual=(Path(repo_root)/PARENT_DIR/src).read_bytes()
            if actual!=content:raise ValueError('M26_REPOSITORY_PARENT_BYTE_MISMATCH:'+src)
        labels.append(dst+'='+e['sha256'])
    actual_epoch=hashlib.sha256('\n'.join(labels).encode('utf8')).hexdigest()
    if actual_epoch!=TRUST_EPOCH:raise ValueError('M26_PIN_EPOCH_MISMATCH')
    if repo_root is not None:
        proc=subprocess.run(['git','-C',str(repo_root),'merge-base','--is-ancestor',PARENT,'HEAD'],capture_output=True,text=True)
        if proc.returncode!=0:raise ValueError('M26_GIT_ANCESTRY_FAIL')
    return len(tracked)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root')
    opts=parser.parse_args()
    count=check(opts.repo_root)
    print('M27_M26_PARENT: PASS | ancestor=%s | pinned_files=%d | git_ancestry=%s | source_read_only=true' %
          (PARENT[:12],count,str(bool(opts.repo_root)).lower()))
