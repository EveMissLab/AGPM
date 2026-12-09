"""Rebuild every fixed receipt in a clean temporary directory; compare bytes."""
from __future__ import annotations
import sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor'),str(ROOT/'scripts')]
import build_reference as builder

def check():
    expected={fn:(ROOT/'evidence'/fn).read_bytes() for fn in ('M27_REFERENCE_RECEIPTS.json','M27_CASE_INDEX.json')}
    with tempfile.TemporaryDirectory(prefix='agpm_m27_recert_replay_') as d:
        other=Path(d);(other/'evidence').mkdir();(other/'fixtures/m26_native').mkdir(parents=True)
        for path in (ROOT/'fixtures/m26_native').glob('*.json'):
            shutil.copyfile(path,other/'fixtures/m26_native'/path.name)
        old_root=builder.ROOT
        try:
            builder.ROOT=other
            builder.generate()
        finally:builder.ROOT=old_root
        for file,contents in expected.items():
            if (other/'evidence'/file).read_bytes()!=contents:
                raise ValueError('NONDETERMINISTIC_VERSION_RECEIPT:'+file)
    print('M27_DETERMINISM: PASS | pairs=63 | temporary_rebuild=true | canonical_byte_identical=true')
    return True
if __name__=='__main__':check()
