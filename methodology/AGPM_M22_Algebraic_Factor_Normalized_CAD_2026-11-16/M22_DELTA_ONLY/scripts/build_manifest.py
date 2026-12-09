"""Deterministic cross-platform M22 release manifest generator.

Maintainers may run this only while preparing a *new* version. Never
regenerate an existing historical manifest to hide failed verification.
"""
from __future__ import annotations
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2]


def manifest():
    files=[]
    listing=sorted((p for p in ROOT.rglob('*') if p.is_file()
                    and p.name!='SHA256_MANIFEST.json' and '__pycache__' not in p.parts
                    and not p.name.endswith(('.pyc','.pyo','.DS_Store'))),
                   key=lambda p:p.relative_to(ROOT).as_posix())
    for p in listing:
        raw=p.read_bytes()
        files.append({'path':p.relative_to(ROOT).as_posix(),
                      'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    return {'schema':'agpm-m22-validated-additive-release-v1',
            'parent_commit':'1342e2f8bd64ec1204bda515d2141c411507e712',
            'execution_status':'MODEL_CONTAINER_PRELOCAL_ONLY',
            'scope':'RESTRICTED_BIVARIATE_FACTOR_NORMALIZED_CAD_UP_TO_QUARTIC_ALGEBRAIC_BASE_AND_Y_FOUR',
            'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,'general_cad':False,
            'files':files}

if __name__=='__main__':
    d=manifest()
    (ROOT/'SHA256_MANIFEST.json').write_bytes((json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8'))
    print('M22_MANIFEST_CREATED:',len(d['files']))
