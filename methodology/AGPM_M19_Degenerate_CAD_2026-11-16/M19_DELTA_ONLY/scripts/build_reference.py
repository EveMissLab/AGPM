"""Generate deterministic full source/receipt evidence with fail-closed checker."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from agpm_m19.producer import status
from agpm_m19.independent_checker import verify
from agpm_m18.producer_free_json import canonical
ROOT=Path(__file__).resolve().parents[1]

def generate():
    cases=[];meta=[];count_roots=count_cells=repeat=shared=0; old_n=new_n=0
    for path in sorted((ROOT/'fixtures/m18_sources').glob('*.json'), key=lambda p: p.name)+sorted((ROOT/'fixtures/m19_new').glob('*.json'), key=lambda p: p.name):
        src=json.loads(path.read_text(encoding='utf-8'))
        ans=status(src)
        if ans['status']!='CERTIFIED':raise ValueError(f'NON_CERTIFIED_SOURCE: {path.name} {ans}')
        rec=ans['receipt'];checked=verify(rec)
        if not checked.accepted:raise ValueError(f'INDEPENDENT_REJECTION: {path.name} {checked.detail}')
        if path.stem!=src['source_id']:raise ValueError('SOURCE_NAME_MISMATCH')
        group=path.parent.name
        cases.append({'source_id':src['source_id'],'group':group,'receipt':rec})
        p=rec['proof'];nr=len(p['x_root_intervals']);nc=sum(len(r['cells']) for r in p['x_cells'])
        dr=len(p['degeneracy_ledger']['repeated_discriminants']);ds=len(p['degeneracy_ledger']['shared_resultants'])
        count_roots+=nr;count_cells+=nc;repeat+=dr;shared+=ds
        old_n+=(group=='m18_sources');new_n+=(group=='m19_new')
        meta.append({'source_id':src['source_id'],'group':group,'truth':rec['result']['truth'],
                     'quantifier':src['quantifier'],'base_roots':nr,'cells':nc,'repeated':dr,'shared':ds,
                     'source_sha256':rec['source_sha256']})
    return {'schema':'agpm-m19-source-proof-receipts-v1','cases':cases},{
       'schema':'agpm-m19-source-case-index-v1','source_count':len(cases),
       'm18_sources':old_n,'m19_new_sources':new_n,'critical_base_roots':count_roots,
       'two_dimensional_cells':count_cells,'repeated_discriminant_identities':repeat,
       'zero_resultant_pair_identities':shared,'cases':meta,
       'limitations':{'rh_proved':False,'grh_proved':False,'bsd_proved':False,
                      'lean_coq_checked':False,'general_cad':False,'complete_qe':False}}

def write():
    receipts,idx=generate()
    for name,obj in [('M19_REFERENCE_RECEIPTS.json',receipts),('M19_CASE_INDEX.json',idx)]:
        (ROOT/'evidence'/name).write_bytes(canonical(obj))
    print('M19_REFERENCE: PASS', {k:v for k,v in idx.items() if k not in ('cases','limitations')})
if __name__=='__main__':write()
