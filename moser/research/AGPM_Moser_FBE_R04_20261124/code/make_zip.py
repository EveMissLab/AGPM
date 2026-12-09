"""Bit-reproducible single-ZIP builder. Assumes source manifest already validates."""
from __future__ import annotations
import sys,zipfile
from pathlib import Path
from verify_package import verify


def make(root:Path, destination:Path):
    root=Path(root);destination=Path(destination);verify(root)
    archive_root=root.name
    with zipfile.ZipFile(destination,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(root.rglob('*')):
            if not p.is_file():continue
            rel=p.relative_to(root).as_posix()
            name=f'{archive_root}/{rel}'
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o100644<<16)
            z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return destination

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
    destination=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root.parent/(root.name+'.zip')
    print(make(root,destination))
