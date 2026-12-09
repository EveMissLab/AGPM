"""Create the self-checking M26 content SHA-256 manifest (content only)."""
from __future__ import annotations
import sys,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'M26_DELTA_ONLY/src'),str(ROOT/'M26_DELTA_ONLY/vendor')]
from agpm_m26.independent_checker import GUARDS,PARENT

def build():
    rows=[]
    for f in sorted(ROOT.rglob('*'),key=lambda p:p.relative_to(ROOT).as_posix()):
        if not f.is_file():continue
        path=f.relative_to(ROOT).as_posix()
        if path=='SHA256_MANIFEST.json' or '__pycache__' in path or path.endswith(('.pyc','.pyo','.DS_Store')):continue
        raw=f.read_bytes()
        rows.append({'path':path,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    manifest={'schema':'agpm-m26-obligation-proof-core-release-v1','parent_commit':PARENT,
              'scope':'RESTRICTED_M25_NATIVE_OBLIGATION_DAG_FIXED_DEPENDENCY_CORE',
              'execution_status':'MODEL_CONTAINER_PRELOCAL_ONLY','guards':dict(GUARDS),'files':rows}
    (ROOT/'SHA256_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8',newline='\n')
    return len(rows)
if __name__=='__main__':print('M26_BUILD_MANIFEST: PASS | entries=',build())
