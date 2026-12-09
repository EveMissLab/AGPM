"""Deterministic M25 evidence builder. Not a trusted proof checker."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m25.producer import status
from agpm_m25.independent_checker import verify


def dump(o):return (json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
def write(name,obj):(ROOT/'evidence'/name).write_bytes(dump(obj))

def generate(write_files=True):
    rows=[];index=[]; statuses={'CERTIFIED':0,'UNKNOWN':0};closed=conditional=0
    native={};modes={}
    for path in sorted((ROOT/'fixtures').glob('*.json'),key=lambda x:x.name):
        f=json.loads(path.read_text(encoding='utf-8'))
        kw={k:f[k] for k in ('style','m24_mode','m24_witness','m13_mode','m13_proof','hypothesis_value')}
        kw['graph_id']=f['case_id']
        ans=status(f['source'],**kw)
        if ans['status']!=f['expected_status']:
            raise ValueError('UNEXPECTED_STATUS:'+path.name+':'+str(ans))
        statuses[ans['status']]+=1
        if ans['status']=='CERTIFIED':
            rec=ans['graph'];v=verify(rec)
            if not v.accepted:raise ValueError('EVIDENCE_CHECKER_REJECT:'+f['case_id']+':'+v.detail)
            if v.status=='CLOSED':closed+=1
            else:conditional+=1
            for n in rec['nodes']:
                native[n['rule']]=native.get(n['rule'],0)+1
            if f['m24_mode']:modes[f['m24_mode']]=modes.get(f['m24_mode'],0)+1
            rows.append({'case':f['case_id'],'status':'CERTIFIED','graph':rec})
            idx={'case':f['case_id'],'status':v.status,'nodes':len(rec['nodes']),
                 'root_formula':rec['root_claim']['formula']['tag'],
                 'm13':f['m13_mode'] is not None,'m24_mode':f['m24_mode']}
        else:
            rows.append({'case':f['case_id'],'status':'UNKNOWN','reason':ans['reason']})
            idx={'case':f['case_id'],'status':'UNKNOWN','reason':ans['reason']}
        index.append(idx)
    ref={'schema':'agpm-m25-reference-graphs-v1','parent_commit':'46144a6bcf695b1b91702a38b354898630812162',
         'cases':rows,'summary':{'cases':len(rows),'certified':statuses['CERTIFIED'],'unknown':statuses['UNKNOWN'],
                               'closed':closed,'conditional':conditional,'native_modes':native,'m24_modes':modes}}
    ix={'schema':'agpm-m25-case-index-v1','rows':index,'summary':ref['summary']}
    if write_files:
        write('M25_REFERENCE_GRAPHS.json',ref)
        write('M25_CASE_INDEX.json',ix)
    return ref,ix

if __name__=='__main__':
    x,y=generate()
    print('M25_BUILD_REFERENCE: PASS | '+str(x['summary']))
