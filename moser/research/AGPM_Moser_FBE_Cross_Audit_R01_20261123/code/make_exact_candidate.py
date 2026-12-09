"""Convert an independent numerical candidate into an exact rational length-1 polygonal curve."""
from __future__ import annotations
import json, math
from pathlib import Path
from fractions import Fraction as F
from numeric_adversary_probe import Engine

DATA=Path(__file__).resolve().parents[1]/'data'
def fstr(x):return str(x.numerator)+'/'+str(x.denominator)
def build(source=None,denom=100000):
    z=json.loads((source or DATA/'numeric_search_5seg_seed77.json').read_text())
    fs=[F(round(a*denom),denom) for a in z['lengths'][:-1]]
    fs.append(F(1)-sum(fs))
    ts=[F(round(math.tan(a/2)*denom),denom) for a in z['turns']]
    pts=[(F(0),F(0))];ux,uy=F(1),F(0)
    dirs=[]
    for k,l in enumerate(fs):
        dirs.append((ux,uy)); px,py=pts[-1];pts.append((px+l*ux,py+l*uy))
        if k<len(ts):
            t=ts[k];c=(F(1)-t*t)/(F(1)+t*t);s=2*t/(F(1)+t*t)
            ux,uy=ux*c-uy*s,ux*s+uy*c
    assert sum(fs)==F(1)
    assert all(u*u+v*v==1 for u,v in dirs)
    import numpy as np
    r=Engine(angles=4096).detailed(np.array([[float(x),float(y)] for x,y in pts]))
    cert={'schema':'agpm-moser-cross-audit-r01-unit-arc','historical_source_commit':'52e685637cc859ca5f9f4efd7ba26aca8807b7d4','status':'EXACT_RATIONAL_CURVE_AWAITING_ALL_SO2_CERTIFICATE','segment_lengths':[fstr(x) for x in fs], 'cayley_turns':[fstr(x) for x in ts], 'vertices':[[fstr(a),fstr(b)] for a,b in pts], 'numeric_probe':{'min_translation_slack':r[0],'theta':r[1],'angles':4096}}
    (DATA/'exploratory_5seg_converted.json').write_text(json.dumps(cert,ensure_ascii=False,indent=2)+'\n')
    print('candidate nseg',len(fs),'minimax slack',r,'lengths',cert['segment_lengths'],'turns',cert['cayley_turns']);return cert
if __name__=='__main__':build()
