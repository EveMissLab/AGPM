from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import algebra as a
from stress_falsification import build

def main():
    r=build();raw=(ROOT/'evidence/M20_STRESS_FALSIFICATION.json').read_bytes()
    if raw!=a.canonical(r):raise ValueError('STRESS_FROZEN_BYTES_MISMATCH')
    print('M20_STRESS_REPLAY: PASS | sources='+str(r['sources'])+' | sampled='+str(r['sampled'])+' | not_proof=true')

if __name__=='__main__':main()
