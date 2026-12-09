"""Explicit --write build or --check exact byte-identical M23 SHA-256 release inventory."""
from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'SHA256_MANIFEST.json'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,'general_cad':False,'lean_checked':False}
COUNTS={'fixtures':34,'certificates':30,'unknown':4,'unit_tests':261,'stress_sources':120,'stress_rational_samples':2880}

def make():
    files=[]
    for path in sorted(ROOT.rglob('*'),key=lambda x:x.relative_to(ROOT).as_posix()):
        if not path.is_file():continue
        rel=path.relative_to(ROOT).as_posix()
        if rel=='SHA256_MANIFEST.json' or '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        raw=path.read_bytes()
        files.append({'path':rel,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    return {'schema':'agpm-m23-release-v1','parent_commit':'a7f959297973b8638e5ee7103ab8c5cf80b42b4d',
            'execution_status':'MODEL_CONTAINER_PRELOCAL_ONLY','files':files,
            'scope_guards':GUARDS,'counts':COUNTS}

if __name__=='__main__':
    value=json.dumps(make(),ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    if sys.argv[1:]==['--write']:
        MANIFEST.write_text(value,encoding='utf-8',newline='\n')
        print('M23_MANIFEST_WRITTEN: entries='+str(len(make()['files'])))
    elif sys.argv[1:]==['--check']:
        if not MANIFEST.is_file() or MANIFEST.read_bytes()!=value.encode('utf-8'):raise SystemExit('MANIFEST_REPLAY_MISMATCH')
        print('M23_MANIFEST_REPLAY: PASS | entries='+str(len(make()['files'])))
    else:raise SystemExit('Use --write or --check')
