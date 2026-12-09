"""Deterministic source bundle with normal ZIP/CRC verification."""
from pathlib import Path
import zipfile,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent / (ROOT.name+'.zip')
OUT.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
    files=sorted((p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts),key=lambda p: p.relative_to(ROOT).as_posix())
    for p in files:
        rel=ROOT.name+'/'+p.relative_to(ROOT).as_posix()
        info=zipfile.ZipInfo(rel,date_time=(1980,1,1,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=(0o100644<<16)
        info.create_system=3
        z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(OUT,'r') as z:
    assert z.testzip() is None
print('ZIP',OUT,'members',len(files),'bytes',OUT.stat().st_size)
