"""Explicit on-demand M15 proof and independent audit, no hidden Git writes.

Examples:
  python m15_cli.py prove source.json --out result.json
  python m15_cli.py verify result.json
  python m15_cli.py bridge m14-source.json --out m14-bridge.json
  python m15_cli.py verify-bridge m14-bridge.json
"""
import argparse,json,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from agpm_m15.producer import produce,canon
from agpm_m15.independent_checker import verify
from agpm_m15.adapter_m14 import produce_bridge
from agpm_m15.adapter_checker import verify_bridge


def main():
    p=argparse.ArgumentParser(description='AGPM M15 exact univariate Sturm proof CLI')
    p.add_argument('command',choices=('prove','verify','bridge','verify-bridge'))
    p.add_argument('source',help='UTF-8 JSON source/receipt; no implicit lookup')
    p.add_argument('--out',default=None,help='Output receipt path for prove/bridge; must not already exist')
    a=p.parse_args()
    inp=Path(a.source)
    if inp.stat().st_size>1024*1024:raise ValueError('INPUT_BYTE_LIMIT_1MiB')
    doc=json.loads(inp.read_text('utf-8'))
    if a.command=='prove':
        result=produce(doc);ok=verify(result)
    elif a.command=='verify':
        result=doc;ok=verify(result)
    elif a.command=='bridge':
        result=produce_bridge(doc);ok=verify_bridge(result)
    else:
        result=doc;ok=verify_bridge(result)
    if not ok.accepted:raise ValueError('INDEPENDENT_CHECK_FAILED '+ok.detail)
    if a.command in ('prove','bridge'):
        if a.out is None:raise ValueError('OUTPUT_PATH_REQUIRED')
        out=Path(a.out)
        with out.open('xb') as f:f.write(canon(result))
        print('M15_CLI: PASS | action='+a.command+' | output='+str(out)+' | '+str(result.get('result',result.get('m15_receipt',{}).get('result'))))
    else:
        print('M15_CLI: PASS | action='+a.command+' | '+ok.detail)

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError) as e:
        print('M15_CLI: REJECTED | '+str(e),file=sys.stderr)
        raise SystemExit(2)
