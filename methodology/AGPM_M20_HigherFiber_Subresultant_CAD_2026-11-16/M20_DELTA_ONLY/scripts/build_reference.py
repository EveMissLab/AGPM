"""Deterministic source/receipt producer; independent checker is a hard gate.
Never rebuild in place inside a source-controlled parent checkout.
"""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m20 import algebra as a
from agpm_m20.producer import status
from agpm_m20.independent_checker import verify

def build():
    cases=[];counts={'CERTIFIED':0,'UNKNOWN':0,'REJECTED_SOURCE':0}
    total_base=total_y=total_cells=0
    for p in sorted((ROOT/'fixtures').glob('*.json'),key=lambda p:p.name):
        src=json.loads(p.read_bytes())
        if src.get('source_id')!=p.stem:raise ValueError('SOURCE_ID_FILENAME_MISMATCH:'+p.name)
        r=status(src);sta=r['status']
        counts[sta]+=1
        if sta=='CERTIFIED':
            rec=r['receipt'];v=verify(rec)
            if not v.accepted:raise ValueError('INDEPENDENT_SOURCE_REJECTED:'+p.name+':'+v.detail)
            proof=rec['proof'];nr=len(proof['critical_x_roots'])
            ny=sum(len(row['fiber_root_intervals']) for row in proof['x_cells'])
            nc=sum(len(row['cells']) for row in proof['x_cells'])
            total_base+=nr;total_y+=ny;total_cells+=nc
            cases.append({'source_id':p.stem,'status':'CERTIFIED','receipt':rec})
        else:
            if sta!='UNKNOWN' or 'receipt' in r:raise ValueError('UNEXPECTED_NONPROVED_SOURCE:'+p.name)
            cases.append({'source_id':p.stem,'status':'UNKNOWN','reason':r['reason']})
    report={'schema':'agpm-m20-reference-index-v1','source_count':len(cases),
            'status_counts':counts,'base_real_critical_roots':total_base,
            'vertical_isolated_roots':total_y,'two_dimensional_cells':total_cells,
            'rh_proved':False,'grh_proved':False,'bsd_proved':False,
            'general_cad':False,'lean_coq_checked':False,
            'source_of_truth':'M20_FIXTURES_AND_INDEPENDENT_REPLAY'}
    return {'schema':'agpm-m20-reference-ledger-v1','cases':cases},report

if __name__=='__main__':
    dat,idx=build()
    (ROOT/'evidence/M20_REFERENCE_RECEIPTS.json').write_bytes(a.canonical(dat))
    (ROOT/'evidence/M20_CASE_INDEX.json').write_bytes(a.canonical(idx))
    print('M20_BUILD: PASS |',idx['status_counts'],'| cells=',idx['two_dimensional_cells'])
