from __future__ import annotations
from build_reference import build
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    r,i=build()
    for name,obj in [('M24_REFERENCE_GRAPHS.json',r),('M24_CASE_INDEX.json',i)]:
        content=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
        if content!=(ROOT/'evidence'/name).read_bytes():raise ValueError('M24_REFERENCE_BYTES_CHANGED:'+name)
    print(f'M24_DETERMINISM: PASS | sources={len(r["cases"])} receipts={len(r["cases"])} canonical_byte_identical=true')
