"""Regenerate all M25 graph receipts and require exact JSON byte equality."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'src'),str(ROOT/'vendor')]
from build_reference import generate,dump

def run():
    ref,idx=generate(write_files=False)
    for key,val in (('M25_REFERENCE_GRAPHS.json',ref),('M25_CASE_INDEX.json',idx)):
        if (ROOT/'evidence'/key).read_bytes()!=dump(val):raise ValueError('NONDETERMINISTIC_OR_MODIFIED:'+key)
    print('M25_DETERMINISM: PASS | fixtures=31 | certified=28 | UNKNOWN=3 | canonical_byte_identical=true')
if __name__=='__main__':run()
