"""One-source CLI. A failed search is UNKNOWN, never false."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from agpm_m17.producer import produce,Unknown
from agpm_m17.independent_checker import verify
from agpm_m17._m16_producer_ref import canon

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--input',required=True);parser.add_argument('--output');args=parser.parse_args()
    source=json.loads(Path(args.input).read_text('utf-8'))
    try:
        receipt=produce(source)
        verdict=verify(receipt)
        if not verdict.accepted:raise ValueError('INDEPENDENT_M17_REJECTED:'+verdict.detail)
        output={'status':'CERTIFICATE_ACCEPTED','receipt':receipt,'rh_proved':False,'general_cad':False}
    except (Unknown,ValueError,ArithmeticError,TypeError,IndexError) as e:
        output={'status':'UNKNOWN_NO_CERTIFICATE','reason':str(e),'rh_proved':False,'general_cad':False}
    if args.output:Path(args.output).write_bytes(canon(output))
    print('M17_CLI:',output['status'])
    if output['status']!='CERTIFICATE_ACCEPTED':raise SystemExit(2)

if __name__=='__main__':main()
