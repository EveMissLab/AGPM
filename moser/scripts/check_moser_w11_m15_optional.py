"""Optional *native* AGPM M15 cross-check of selected W11 quadratic leaves.

This is NOT automatically part of W11's trusted core. Requires a separate,
locally verified M15 source tree, passed explicitly as --m15-src.
Any mismatch is a hard failure; unavailable M15 is never reported as PASS.
"""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction as F
import argparse,importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w11_checker import verify as check11
from eml_t2a.agpm.moser_w11_core import proof_coefficients
from eml_t2a.agpm import moser_w10_core as w10


def bounded(z):return z.numerator.bit_length()<=64 and z.denominator.bit_length()<=64


def build_m15_sources(reference,limit=4):
    from eml_t2a.agpm.moser_w11_checker import angle_list
    cert=reference['profiles'][0]['certificate']
    if not check11(cert).accepted:raise RuntimeError('W11 main certificate rejected')
    paths=w10.dictionary();cells=angle_list()
    rhs=tuple(h-F(87,65536) for h in w10.SUPPORTS)
    found=[]
    for path_index in (0,5,42,1088):
        row=cert['placements'][path_index]
        t,r,hand=cells[row['angle_cell_index']]
        v=tuple(F(z) for z in row['translation'])
        for j,p in enumerate(paths[path_index]):
            for k,(n,h) in enumerate(zip(w10.NORMALS,rhs)):
                coeff=proof_coefficients(p,n,v,h,w10.EPS)
                if all(bounded(z) for z in coeff) and bounded(t-r) and bounded(t+r):
                    found.append({'schema':'agpm-m15-univariate-source-v1',
                                  'source_id':f'W11_P{path_index}_V{j}_F{k}',
                                  'variable':'x',
                                  'domain':{'lower':str(t-r),'upper':str(t+r),
                                            'lower_closed':True,'upper_closed':True},
                                  'atoms':[{'coeffs':[str(z) for z in coeff],'relation':'<='}],
                                  'formula':{'atom':0},'quantifier':'FORALL'})
                    break
            if len(found)>=limit:return found
    if not found:raise RuntimeError('no <=64-bit M15-compatible witness leaves')
    return found


def run(m15_src,receipt_path):
    m15_src=Path(m15_src).resolve(strict=True)
    if not (m15_src/'agpm_m15'/'producer.py').is_file() or not (m15_src/'agpm_m15'/'independent_checker.py').is_file():
        raise RuntimeError('AGPM M15 native source/checker missing')
    sys.path.insert(0,str(m15_src))
    from agpm_m15.producer import produce
    from agpm_m15.independent_checker import verify
    doc=json.loads(Path(receipt_path).read_text('utf8'))
    cases=build_m15_sources(doc)
    passed=0
    for source in cases:
        native=produce(source)
        check=verify(native)
        if not check.accepted or native['result']['truth'] is not True:
            raise RuntimeError(f'M15 native independent validation failed: {source["source_id"]}, {check}')
        passed+=1
    print('M15_NATIVE_OPTIONAL: PASS | W11 exact source leaf crosschecks='+str(passed)+
          ' | M15 validated externally; NOT a full 1089-path M15 proof')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--m15-src',required=True)
    ap.add_argument('--receipt',default=str(ROOT/'evidence/AGPM_MOSER_W11_REFERENCE_REPLAY.json'))
    args=ap.parse_args()
    try:run(args.m15_src,args.receipt)
    except Exception as e:print('M15_NATIVE_OPTIONAL: FAIL | '+str(e),file=sys.stderr);raise SystemExit(2)
