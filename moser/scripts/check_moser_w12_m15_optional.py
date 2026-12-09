"""Optional native M15 cross-check of eligible W12 REAL cubic leaves.

This is a finite sampled cross-check only, not an AGPM-M15 attestation for
all 26,136 W12 facet-vertex obligations. Unsupported coefficient budgets are
skipped explicitly; Python's W12 independent checker remains primary.
"""
from __future__ import annotations
from pathlib import Path
import argparse,sys,json
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w10_core as w10, moser_w12_checker as w12

def run(src):
    folder=Path(src).resolve(strict=True)
    if not (folder/'agpm_m15/producer.py').is_file():
        raise RuntimeError('M15Src must be the directory containing agpm_m15/')
    sys.path.insert(0,str(folder))
    from agpm_m15.producer import produce
    from agpm_m15.independent_checker import verify
    receipt=json.loads((ROOT/'evidence/AGPM_MOSER_W12_REFERENCE_REPLAY.json').read_text('utf8'))
    cert=receipt['profiles'][0]['certificate']
    if not w12.verify(cert).accepted:raise RuntimeError('W12 parent test not verified')
    paths=w10.dictionary();cells=w12.old.angle_list()+((F(-385,512),F(1,65536),1),(F(385,512),F(1,65536),1))
    n,h0=w12.old.geometry();rhs=tuple(z-F(132,65536) for z in h0)
    used=0;incompatible=0
    for row in cert['placements'][:60]:
        i=row['path_index'];t,r,_=cells[row['angle_cell_index']];l=t-r;h=t+r
        a=tuple(F(v) for v in row['translation_left']);b=tuple(F(v) for v in row['translation_right'])
        for point in paths[i]:
            for normal,limit in zip(n,rhs):
                cc=list(w12.curve_poly(point,normal,l,h,a,b,limit))
                while len(cc)>1 and cc[-1]==0:cc.pop()
                if any(max(v.numerator.bit_length(),v.denominator.bit_length())>64 for v in cc):
                    incompatible+=1;continue
                s={'schema':'agpm-m15-univariate-source-v1','source_id':'W12_CUBIC_'+str(used),
                   'variable':'x','domain':{'lower':str(l),'upper':str(h),
                            'lower_closed':True,'upper_closed':True},
                   'atoms':[{'coeffs':[str(x) for x in cc],'relation':'<='}],
                   'formula':{'atom':0},'quantifier':'FORALL'}
                v=produce(s);check=verify(v)
                if not check.accepted or v['result']['truth'] is not True:
                    raise RuntimeError('native M15 rejected a W12 compatible cubic')
                used+=1
                if used==10:break
            if used==10:break
        if used==10:break
    if used==0:raise RuntimeError('no native M15-eligible W12 cubic found')
    print('M15 OPTIONAL: PASS | native M15 independently checked',used,
          'actual W12 cubic obligations; skipped coefficient-budget cases',incompatible,
          '| NOT a complete W12 native M15 attestation')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--m15-src',required=True);a=p.parse_args();run(a.m15_src)
