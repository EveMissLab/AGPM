"""Byte-stable exact replay of falsification-only stress evidence."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_reference import encoded
from stress_falsification import run
if __name__=='__main__':
    r=run()
    if (ROOT/'evidence/M21_STRESS_FALSIFICATION.json').read_bytes()!=encoded(r):raise SystemExit('M21_STRESS_NOT_REPRODUCIBLE')
    print(f'M21_STRESS: PASS | sources=60 | accepted={r["accepted"]} | unknown={r["unknown"]} | forged_opposite_rejected={r["forged_opposite_rejected"]} | rational_samples={r["sampled_rational_points"]} | NOT_MATHEMATICAL_PROOF')
