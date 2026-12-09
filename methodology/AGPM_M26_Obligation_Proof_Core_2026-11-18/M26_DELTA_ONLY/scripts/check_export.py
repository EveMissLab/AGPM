"""CLI: python check_export.py M26_DELTA_ONLY/examples/M26_EXPORTED_CLOSED.json"""
from __future__ import annotations
import sys,argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m26.export_checker import verify_export

def main():
    ap=argparse.ArgumentParser();ap.add_argument('file',type=Path);a=ap.parse_args()
    source=json.loads(a.file.read_text('utf-8'))
    v=verify_export(source)
    print(v.detail)
    return 0 if v.accepted else 1
if __name__=='__main__':sys.exit(main())
