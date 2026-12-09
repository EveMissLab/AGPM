"""Deterministic ZIP for this audit; neither source nor math bytes are modified."""
from pathlib import Path
import zipfile,sys
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'AGPM_Moser_FBE_Cross_Audit_R01_20261123.zip'
EXCLUDE={'__pycache__','.pytest_cache','.DS_Store'}
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and not any(n in EXCLUDE for n in p.parts) and p.suffix not in {'.pyc','.pyo'})
with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files:
        rel=p.relative_to(ROOT).as_posix();info=zipfile.ZipInfo('AGPM_Moser_FBE_Cross_Audit_R01_20261123/'+rel,(2026,11,23,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
        z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print('ZIP',OUT,'files',len(files),'bytes',OUT.stat().st_size)
