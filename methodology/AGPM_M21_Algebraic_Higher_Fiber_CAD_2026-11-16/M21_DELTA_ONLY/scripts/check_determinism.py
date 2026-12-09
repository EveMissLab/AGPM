"""Regenerate every source receipt in memory; compare exact canonical bytes."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from build_reference import build,encoded
if __name__=='__main__':
    x,y=build()
    if (ROOT/'evidence/M21_CASE_INDEX.json').read_bytes()!=encoded(x) or (ROOT/'evidence/M21_REFERENCE_RECEIPTS.json').read_bytes()!=encoded(y):
        raise SystemExit('M21_NONDETERMINISM_OR_SOURCE_MUTATION')
    print(f'M21_DETERMINISM: PASS | fixtures={len(x["cases"])} | accepted={x["counts"]["CERTIFIED"]} | UNKNOWN={x["counts"]["UNKNOWN"]} | byte_identical=true')
