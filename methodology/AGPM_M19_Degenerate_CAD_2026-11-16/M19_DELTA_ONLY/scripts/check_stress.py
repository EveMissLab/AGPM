from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'src'))
from stress_falsification import compute
from agpm_m18.producer_free_json import canonical

def main():
    result=compute()
    if canonical(result)!=(ROOT/'evidence/M19_STRESS_FALSIFICATION.json').read_bytes():
        raise ValueError('FALSIFICATION_RECEIPT_NOT_REPRODUCIBLE')
    print(f'M19_STRESS: PASS | sources=45 | accepted={result["accepted"]} | UNKNOWN={result["unresolved"]} | forged opposite rejected={result["forged_opposite_rejected"]} | sampled={result["rational_points_scanned"]} | NOT_MATHEMATICAL_PROOF')
if __name__=='__main__':main()
