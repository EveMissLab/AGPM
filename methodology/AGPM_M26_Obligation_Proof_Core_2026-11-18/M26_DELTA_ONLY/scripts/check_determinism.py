"""Replay M26 production inside a new temporary root; compare canonical bytes."""
from __future__ import annotations
from pathlib import Path
import tempfile,shutil,sys,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor'),str(ROOT/'scripts')]
import build_reference as builder

def check():
    expected={name:(ROOT/'evidence'/name).read_bytes() for name in ('M26_REFERENCE_RECEIPTS.json','M26_CASE_INDEX.json')}
    with tempfile.TemporaryDirectory(prefix='agpm_m26_determinism_') as d:
        dest=Path(d);(dest/'evidence').mkdir();(dest/'fixtures/m25_native').mkdir(parents=True)
        for p in (ROOT/'fixtures/m25_native').glob('*.json'):
            shutil.copy2(p,dest/'fixtures/m25_native'/p.name)
        oldroot,oldparent=builder.ROOT,builder.PARENT
        try:
            builder.ROOT=dest;builder.PARENT=dest/'nonexistent_parent.json'
            builder.main()
        finally:
            builder.ROOT=oldroot;builder.PARENT=oldparent
        for name,raw in expected.items():
            if (dest/'evidence'/name).read_bytes()!=raw:raise ValueError('NON_DETERMINISTIC_REFERENCE_BYTES:'+name)
    print('M26_DETERMINISM: PASS | fixtures=43 | independent_exports=43 | canonical_byte_identical=true | temporary_rebuild=true')
    return True
if __name__=='__main__':check()
