"""Read-only byte-pinning against parent M25 source, optional Git ancestry."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent
PARENT='947a6fe66ddb2b4a89751c7fc35e725d54c89c47'
PARENT_DIR='AGPM_M25_Conditional_Semantic_Proof_Graph_2026-11-18'

def check(repo_root=None):
    pin=json.loads((ROOT/'references/M25_PARENT_SHA256_PIN.json').read_text('utf-8'))
    if (type(pin) is not dict or set(pin)!={'schema','parent_commit','files'}
      or pin['schema']!='agpm-m26-m25-byte-pin-v1' or pin['parent_commit']!=PARENT
      or type(pin['files']) is not list or len(pin['files'])!=35):
        raise ValueError('PARENT_PIN_SCHEMA_OR_CARDINALITY')
    seen=set()
    for r in pin['files']:
        if type(r) is not dict or set(r)!={'parent_path','vendor_path','bytes','sha256'}:
            raise ValueError('BAD_PIN_ENTRY')
        if r['vendor_path'] in seen or not r['vendor_path'].startswith('M26_DELTA_ONLY/vendor/'):
            raise ValueError('DUPLICATE_OR_ESCAPING_VENDOR_PATH')
        seen.add(r['vendor_path'])
        dest=BASE/r['vendor_path'];raw=dest.read_bytes()
        if len(raw)!=r['bytes'] or hashlib.sha256(raw).hexdigest()!=r['sha256']:
            raise ValueError('TAMPERED_M25_PINNED_VENDOR:'+r['vendor_path'])
        if repo_root is not None:
            actual=Path(repo_root)/PARENT_DIR/r['parent_path']
            # parent_path is PARENT_DIR-relative; no write permitted
            src=actual.read_bytes()
            if hashlib.sha256(src).hexdigest()!=r['sha256'] or src!=raw:
                raise ValueError('M25_ACTUAL_REPOSITORY_SOURCE_MISMATCH:'+r['parent_path'])
    if repo_root is not None:
        root=Path(repo_root)
        proc=subprocess.run(['git','-C',str(root),'merge-base','--is-ancestor',PARENT,'HEAD'],capture_output=True,text=True)
        if proc.returncode!=0:raise ValueError('M25_PARENT_NOT_GIT_ANCESTOR')
    return len(pin['files'])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo-root');ns=ap.parse_args()
    n=check(ns.repo_root)
    print(f'M26_M25_PARENT: PASS | ancestor={PARENT[:12]} | vendor_files={n} | '
          f'git_ancestry={str(bool(ns.repo_root)).lower()} | source_read_only=true')
