"""Generate deterministic read-only release candidates; run once before manifest sealing."""
from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m21.producer import status
from agpm_m21.independent_checker import verify

def encoded(v):return (json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
def build():
    result=[];case_index=[];counts={'CERTIFIED':0,'UNKNOWN':0,'REJECTED_SOURCE':0,'M20_NATIVE':0,'ALGEBRAIC_LIFT':0,'algebraic_critical_roots':0,'two_dimensional_cells':0,'vertical_root_intervals':0,'true_claims':0,'false_claims':0}
    files=[]
    for directory in ('m20_baseline','m21_new'):
        files.extend(sorted((ROOT/'fixtures'/directory).glob('*.json'),key=lambda p:p.name))
    for f in files:
        source=json.loads(f.read_text(encoding='utf-8'))
        if f.stem!=source['source_id']:raise ValueError('SOURCE_FILENAME_MISMATCH')
        cand=status(source);flag=cand['status']
        if flag not in counts:raise ValueError('UNEXPECTED_STATUS')
        counts[flag]+=1
        row={'source_id':source['source_id'],'group':f.parent.name,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'status':flag}
        if flag=='CERTIFIED':
            cert=cand['receipt'];ver=verify(cert)
            if not ver.accepted:raise ValueError('REJECTED_CANONICAL_CERT: '+f.name+' '+ver.detail)
            route=cert['route'];counts[route]+=1
            truth=cert['result']['truth'];counts['true_claims' if truth else 'false_claims']+=1
            row['route']=route;row['truth']=truth
            if route=='ALGEBRAIC_LIFT':
                roots=cert['proof']['critical_x_roots'];cells=cert['proof']['x_cells']
                counts['algebraic_critical_roots']+=sum(x['kind']=='quadratic' for x in roots)
                counts['two_dimensional_cells']+=sum(len(c['cells']) for c in cells)
                counts['vertical_root_intervals']+=sum(len(c['fiber_root_intervals']) for c in cells)
            result.append({'group':f.parent.name,'source_id':f.stem,'source':source,'receipt':cert})
        else:
            if flag=='REJECTED_SOURCE':raise ValueError('INVALID_RELEASE_FIXTURE')
            row['reason']=cand.get('reason','UNRESOLVED')
        case_index.append(row)
    index={'schema':'agpm-m21-source-index-v1','parent_m20_reference_cases':21,'m21_new_cases':len(files)-21,
           'cases':case_index,'counts':counts,'rh_proved':False,'grh_proved':False,'bsd_proved':False,
           'lean_coq_checked':False,'general_cad':False}
    evidence={'schema':'agpm-m21-reference-receipts-v1','source_of_truth':'PINNED_ORIGINAL_M20_FIXTURES_PLUS_NEW_M21_FIXTURES',
              'records':result,'counts':counts,'global_proof_claimed':False,'multivariate_qe':False,
              'external_lean_recompiled':False}
    return index,evidence

if __name__=='__main__':
    index,rec=build()
    (ROOT/'evidence/M21_CASE_INDEX.json').write_bytes(encoded(index))
    (ROOT/'evidence/M21_REFERENCE_RECEIPTS.json').write_bytes(encoded(rec))
    print('M21_REFERENCE_BUILT:',index['counts'])
