from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def manifest():
    rows=[]
    paths=sorted((p for p in ROOT.rglob('*') if p.is_file() and p.name!='SHA256_MANIFEST.json'
         and '__pycache__' not in p.parts and '.lake' not in p.parts and not p.name.endswith(('.pyc','.pyo'))),
         key=lambda p:p.relative_to(ROOT).as_posix())
    for p in paths:
        raw=p.read_bytes();rows.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(raw),
                                      'sha256':hashlib.sha256(raw).hexdigest()})
    return {'schema':'agpm-m28-lean-bridge-release-v1',
            'parent_commit':'ebf6050e23c66a68442abcf76f1f8298049f68d3',
            'execution_status':'MODEL_CONTAINER_PYTHON_ONLY_LEAN_KERNEL_PENDING',
            'scope':'M26_M27_NATIVE_REPLAY_OPAQUE_SOURCE_PROPOSITIONAL_LEAN_BRIDGE',
            'guards':{'lean_kernel_passed':False,'rocq_kernel_passed':False,
                      'm25_numerical_theorems_formalized':False,'native_leaves_dischargeable':False,
                      'general_cad':False,'rh_proved':False,'bsd_proved':False,'grh_proved':False,
                      'unconditional_source_theorem':False},'files':rows}

if __name__=='__main__':
    out=ROOT/'SHA256_MANIFEST.json'
    out.write_bytes((json.dumps(manifest(),ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8'))
    print('M28_MANIFEST_BUILT: entries='+str(len(manifest()['files'])))
