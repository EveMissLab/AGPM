"""Build M24 deterministic native verification and semantics/gluing evidence."""
from __future__ import annotations
import sys,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m24.producer import make,compose_independent
from agpm_m24.independent_checker import verify
from agpm_m24.semantics import canonical

def build():
    cases=[];meta=[];count_modes={};verified=[]
    for path in sorted((ROOT/'fixtures').glob('M24_*.json'),key=lambda p:p.name):
        src=json.loads(path.read_text(encoding='utf-8'))
        if src['name']!=path.stem:raise ValueError('SOURCE_CASE_NAME')
        rec=make(src['m22_source'],src['mode'],src['name'],src['grid_x'],src['witness'])
        res=verify(rec)
        if not res.accepted:raise ValueError('INDEPENDENT_REJECT:'+src['name']+' '+res.detail)
        if not rec['root_claim']['concordant']:raise ValueError('NOT_CONCORDANT')
        count_modes[src['mode']]=count_modes.get(src['mode'],0)+1
        cases.append({'case':src['name'],'graph':rec})
        meta.append({'case':src['name'],'mode':src['mode'],'truth':rec['root_claim']['value'],
                     'm22_sha':rec['root_claim']['m22_source_sha256'],
                     'm23_sha':rec['root_claim']['m23_source_sha256'],'graph_sha256':rec['graph_sha256']})
        verified.append(rec)
    if len(cases)<12:raise ValueError('INSUFFICIENT_FIXTURES')
    compos=compose_independent([verified[0],verified[1]],graph_id='M24_COMPOSED_PAIR')
    if not verify(compos).accepted:raise ValueError('COMPOSITE_FAILED')
    return {'schema':'agpm-m24-reference-graphs-v1','cases':cases,'composite':compos},\
           {'schema':'agpm-m24-reference-index-v1','count':len(cases),'modes':count_modes,'cases':meta,
            'composite_nodes':len(compos['nodes'])}

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args()
    receipts,index=build()
    for name,obj in [('M24_REFERENCE_GRAPHS.json',receipts),('M24_CASE_INDEX.json',index)]:
        raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
        path=ROOT/'evidence'/name
        if args.write:path.write_text(raw,encoding='utf-8',newline='\n')
        elif not path.exists() or path.read_bytes()!=raw.encode('utf-8'):
            raise ValueError('DETERMINISM_OR_MISSING_REFERENCE:'+name)
    print(f'M24_REFERENCE: PASS | cases={index["count"]} modes={index["modes"]} composite_nodes={index["composite_nodes"]} byte_identical=true')
