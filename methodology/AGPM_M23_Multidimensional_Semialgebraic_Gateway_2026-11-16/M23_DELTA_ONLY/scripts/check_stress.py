"""Exact deterministic reexecution of falsification-only random stress."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from stress_falsification import run
if __name__=='__main__':run(check=True)
