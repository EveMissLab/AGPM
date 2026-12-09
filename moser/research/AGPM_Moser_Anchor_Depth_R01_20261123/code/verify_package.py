#!/usr/bin/env python3
"""Verify all packaged files except MANIFEST.sha256 against immutable hash list."""
import hashlib
from pathlib import Path


def verify(root:Path)->tuple[int,int]:
    manifest=root/'MANIFEST.sha256'
    lines=manifest.read_text(encoding='utf-8').splitlines()
    listed={}
    for line in lines:
        sha,sep,rel=line.partition('  ')
        if sep!='  ' or len(sha)!=64:
            raise ValueError('bad manifest line')
        if rel in listed:
            raise ValueError('duplicate manifest path')
        listed[rel]=sha
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256' and p.suffix!='.pyc' and '__pycache__' not in p.parts}
    if actual!=set(listed):
        raise ValueError(f'file set mismatch missing={set(listed)-actual} extra={actual-set(listed)}')
    for rel,sha in listed.items():
        path=root/rel
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('path escape or symlink')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError(f'hash mismatch: {rel}')
    return len(listed),sum((root/rel).stat().st_size for rel in listed)

if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    n,bytes_=verify(root)
    print(f'MANIFEST_VERIFIED {n}/{n} files, {bytes_} bytes')
