"""Real tamper tests: attack altered IR, recompute SHA-256, ask independent checker."""
from __future__ import annotations
import sys,json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m28.independent_checker import verify,fingerprint

def refingerprint(ir):
    ir['ir_sha256']=fingerprint({k:v for k,v in ir.items() if k!='ir_sha256'})

def attack(ir,index):
    p=index%12
    if p==0:ir['formal_kernel_status']='LEAN_KERNEL'
    elif p==1:ir['bridge_level']='UNCONDITIONAL_M25_SOURCE_THEOREM'
    elif p==2:ir['source_semantics']='THEORY_OF_REAL_NUMBERS'
    elif p==3:ir['parent_commit']='f'*40
    elif p==4:ir['m26_python_status']='CLOSED' if ir['m26_python_status']=='CONDITIONAL' else 'CONDITIONAL'
    elif p==5:ir['root_claim']['open_assumptions'].append('FORGED')
    elif p==6:ir['nodes'][0]['id']='REWRITTEN_NATIVE'
    elif p==7:ir['native_leaf_contracts'][0]['payload_sha256']='0'*64
    elif p==8:ir['native_leaf_contracts'][0]['formula']={'tag':'and','parts':[]}
    elif p==9:ir['m26_export_sha256']='1'*64
    elif p==10:ir['root_assumption_ledger'].append({'id':'FORGED','formula':ir['root_claim']['formula']})
    else:ir['nodes'][0]['claim']['open_assumptions'].append('HIDDEN')
    refingerprint(ir)

def run():
    sources=sorted((ROOT/'fixtures/m26_exports').glob('*.json'),key=lambda p:p.name)
    rejected=0
    for i in range(120):
        path=sources[i%len(sources)]
        source=json.loads(path.read_text('utf-8'))
        ir=json.loads((ROOT/'fixtures/formal_ir'/path.name).read_text('utf-8'))
        attack(ir,i)
        if verify(ir,source).accepted:raise ValueError('REHASHED_FORGERY_ACCEPTED:'+path.name+':'+str(i))
        rejected+=1
    print(f'M28_FALSIFICATION: PASS | forged_rehashed_rejected={rejected} | source_samples=0 | mathematical_proof=false')
    return rejected
if __name__=='__main__':run()
