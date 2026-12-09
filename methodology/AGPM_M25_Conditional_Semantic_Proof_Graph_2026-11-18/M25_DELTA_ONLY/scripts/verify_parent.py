"""Read-only ancestor / byte-pinned vendor verification for M24 and M13/M15."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PIN=json.loads((ROOT/'references/M24_PARENT_PIN.json').read_text('utf-8'))

def _within(path):
    p=Path(path)
    if p.is_absolute() or '..' in p.parts or not path or '\\' in path:
        raise ValueError('UNSAFE_PINNED_PATH:'+path)
    return p

def check(repo_root=None):
    if set(PIN)!={'schema','parent_commit','m23_parent','m24_original_manifest_entries','vendor_files'}:
        raise ValueError('PIN_SCHEMA_FIELDS')
    if PIN['schema']!='agpm-m25-m24-parent-pin-v1' or PIN['parent_commit']!='46144a6bcf695b1b91702a38b354898630812162':
        raise ValueError('WRONG_PARENT_COMMIT')
    if PIN['m23_parent']!='8154257dc567b3ca9f8195c2afa4c8a699ec0416' or PIN['m24_original_manifest_entries']!=65:
        raise ValueError('PIN_HISTORICAL_SOURCE_MISMATCH')
    rows=PIN['vendor_files']
    if type(rows) is not list or len(rows)!=31:raise ValueError('VENDOR_NUMBER_CHANGED')
    repo=Path(repo_root).resolve() if repo_root is not None else None
    if repo is not None:
        if not repo.is_dir():raise ValueError('REPO_ROOT_NOT_FOUND')
        for sha in (PIN['parent_commit'],PIN['m23_parent']):
            r=subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',sha,'HEAD'],capture_output=True,timeout=30)
            if r.returncode!=0:raise ValueError('GIT_ANCESTRY_MISMATCH:'+sha)
        mani=repo/'AGPM_M24_CrossDomain_Proof_Graph_2026-11-18'/'SHA256_MANIFEST.json'
        m=json.loads(mani.read_text('utf-8'))
        if len(m['files'])!=65 or m['parent_commit']!=PIN['m23_parent']:
            raise ValueError('M24_ORIGINAL_MANIFEST_CHANGED')
    seen=set();legacy=0
    for row in rows:
        if type(row) is not dict or set(row)!={'vendor_path','parent_path','bytes','sha256','source'}:
            raise ValueError('INVALID_PIN_ENTRY')
        vp=_within(row['vendor_path']);pp=_within(row['parent_path'])
        if vp.as_posix() in seen:raise ValueError('DUPLICATE_VENDOR')
        seen.add(vp.as_posix())
        if row['source'] not in ('M24_PINNED','M13_HISTORICAL','M15_HISTORICAL'):
            raise ValueError('UNKNOWN_VENDOR_ORIGIN')
        if row['source']!='M24_PINNED':legacy+=1
        original=(ROOT.parent/vp).read_bytes()
        if len(original)!=row['bytes'] or hashlib.sha256(original).hexdigest()!=row['sha256']:
            raise ValueError('VENDOR_CONTENT_CHANGED:'+str(vp))
        if repo is not None and (repo/pp).read_bytes()!=original:
            raise ValueError('PARENT_SOURCE_NOT_IDENTICAL:'+str(pp))
    return len(rows),legacy,repo is not None

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo-root',default=None);args=p.parse_args()
    n,legacy,anc=check(args.repo_root)
    print(f'M25_M24_PARENT: PASS | ancestor={PIN["parent_commit"][:12]} | pinned_files={n} | historical_m13_m15={legacy} | git_ancestry={str(anc).lower()} | read_only=true')
