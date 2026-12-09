"""Deterministic source package creation, no external dependencies."""
import zipfile
from pathlib import Path
from hashlib import sha256
from sys import argv
root=Path(__file__).resolve().parent.parent
out=Path(argv[1] if len(argv)>1 else root.parent/(root.name+'.zip'))
files=sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in str(p) and p.name!='check_rebuild.json')
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files:
        info=zipfile.ZipInfo(str(Path(root.name)/p.relative_to(root)).replace('\\','/'),date_time=(2026,11,23,0,0,0))
        info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=(0o100644<<16)
        z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(out)
print('members:',len(files))
print('sha256:',sha256(out.read_bytes()).hexdigest())
