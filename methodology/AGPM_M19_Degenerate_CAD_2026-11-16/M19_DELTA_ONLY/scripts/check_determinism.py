"""Byte-exact reexecution of source to cert, including independent validation."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from agpm_m18.producer_free_json import canonical
from build_reference import generate

def main():
    receipts,index=generate()
    for name,obj in [('M19_REFERENCE_RECEIPTS.json',receipts),('M19_CASE_INDEX.json',index)]:
        if canonical(obj)!=(ROOT/'evidence'/name).read_bytes():
            raise ValueError('M19_NONDETERMINISTIC_OR_SOURCE_CHANGED: '+name)
    print(f'M19_DETERMINISM: PASS | receipts={len(receipts["cases"])} | byte-identical=true')
if __name__=='__main__':main()
