#!/usr/bin/env python3
"""Reproducible ZIP builder from the immutable source tree."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import sys


def build(root:Path, out:Path)->None:
    # Deliberately include root folder name so unpack does not litter output dir.
    files=sorted((p for p in root.rglob('*') if p.is_file() and p.suffix!='.pyc' and '__pycache__' not in p.parts),key=lambda x:x.relative_to(root).as_posix())
    with ZipFile(out,'w') as z:
        for p in files:
            arc=root.name+'/'+p.relative_to(root).as_posix()
            info=ZipInfo(arc,date_time=(2026,11,23,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=(0o100644<<16)
            z.writestr(info,p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)

if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: python3 code/make_zip.py <source_folder> <output.zip>')
    build(Path(sys.argv[1]),Path(sys.argv[2]))
    print('ZIP_WRITTEN',sys.argv[2])
