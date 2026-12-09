"""M12-only additive file byte-integrity check; avoids hashing its own manifest."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCHEMA='agpm-m12-additive-sha256-v1'

def check():
    manifest=json.loads((ROOT/'SHA256_MANIFEST_M12_DELTA.json').read_text(encoding='utf-8'))
    if type(manifest) is not dict or set(manifest)!={'schema','base_commit','new_branch_suggestion',
            'canonical_runtime_data','main_modified','papers_modified','files'} or \
        manifest['schema']!=SCHEMA or manifest['base_commit']!='06cc703' or \
        manifest['canonical_runtime_data'] is not False or \
        manifest['main_modified'] is not False or manifest['papers_modified'] is not False:
        raise ValueError('invalid M12 manifest provenance or claims')
    files=manifest['files']
    if type(files) is not list or len(files)!=14:raise ValueError('wrong additive file count')
    seen=set()
    for item in files:
        if type(item) is not dict or set(item)!={'path','sha256','size_bytes'}:
            raise ValueError('manifest shape invalid')
        name=item['path']
        if type(name) is not str or not name or name in seen or '\\' in name:
            raise ValueError('invalid file path')
        seen.add(name)
        path=ROOT/name
        if path.is_symlink() or ROOT.resolve() not in path.resolve().parents:
            raise ValueError('unsafe file path')
        if not path.is_file() or path.stat().st_size!=item['size_bytes']:
            raise ValueError('file missing or byte length changed: '+name)
        sha=hashlib.sha256(path.read_bytes()).hexdigest()
        if sha!=item['sha256']:raise ValueError('file hash mismatch: '+name)
    print(f'AGPM M12 DELTA SHA256 PASSED: {len(files)} / {len(files)}')
    return len(files)
if __name__=='__main__':check()
