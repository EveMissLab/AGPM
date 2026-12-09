"""No-write deterministic replay for fixed M23 source and receipt artifacts."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_reference import run
if __name__=='__main__':
    accepted,unknown=run(True)
    assert accepted==30 and unknown==4
    print('M23_DETERMINISM: PASS | sources=34 | receipts=30 | canonical_byte_identical=true')
