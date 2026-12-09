"""Byte-identical regenerate, without mutating frozen references."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import algebra as a
from build_reference import build

def main():
    data,index=build()
    if a.canonical(data)!=(ROOT/'evidence/M20_REFERENCE_RECEIPTS.json').read_bytes():raise ValueError('RECEIPT_BYTES_CHANGED')
    if a.canonical(index)!=(ROOT/'evidence/M20_CASE_INDEX.json').read_bytes():raise ValueError('INDEX_BYTES_CHANGED')
    print('M20_DETERMINISM: PASS | source fixtures={} | byte-identical=true'.format(index['source_count']))

if __name__=='__main__':main()
