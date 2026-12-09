"""Falsification stress: hostile mutations with recomputed provenance hashes.

The point of this script is adversarial testing, NOT mathematical proof.
"""
from __future__ import annotations
import copy,sys,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m26.independent_checker import verify,digest
from agpm_m26.producer import Builder

KEYS=('schema','method','parent_commit','graph_id','nodes','root','scope_guards')

def reseal(rec):
    rec['graph_sha256']=digest({k:rec[k] for k in KEYS})
    rec['export']['parent_graph_sha256']=rec['graph_sha256']
    rec['export']['export_sha256']=digest({k:v for k,v in rec['export'].items() if k!='export_sha256'})
    return rec

def check():
    ds=json.loads((ROOT/'evidence/M26_REFERENCE_RECEIPTS.json').read_text('utf8'))['cases']
    forged=0
    for i in range(160):
        rec=copy.deepcopy(ds[i%len(ds)]['receipt']);variant=i%8
        if variant==0:
            rec['root_claim']['open_assumptions']=['H_FORGED']
        elif variant==1:
            rec['nodes'][-1]['claim']['open_assumptions']=['H_FORGED']
        elif variant==2:
            rec['nodes'][0]['claim']['formula']['tag']='implies'
        elif variant==3:
            rec['proof_status']='CONDITIONAL' if rec['proof_status']=='CLOSED' else 'CLOSED'
        elif variant==4:
            rec['export']['assumption_ledger'].append({'id':'FAKE','formula':rec['root_claim']['formula']})
        elif variant==5:
            rec['nodes'][-1]['deps']=['NONEXISTENT']
        elif variant==6:
            rec['export']['nodes']=rec['export']['nodes'][:-1]
        else:
            rec['scope_guards']['global_shortest_proof']=True
        reseal(rec)
        v=verify(rec)
        if v.accepted:raise ValueError('REHASHED_FORGERY_ACCEPTED:'+str(i))
        forged+=1
    # Stress much larger than M25's original 48-node cap using valid, redundant DAG nodes.
    g=json.loads((ROOT/'fixtures/m25_native/M25_EQ_ZERO_EXISTS.json').read_text('utf8'))
    scales=[]
    for seed in range(30):
        b=Builder('STRESS_'+str(seed));b.native('BASE',g)
        root='BASE'
        depth=seed*7+20
        for i in range(depth):root=b.alias('R'+str(i),root)
        b.native('SIDE',g)
        junk='SIDE'
        for i in range(seed*11):junk=b.alias('X'+str(i),junk)
        rec=b.finish(root);v=verify(rec)
        if not v.accepted:raise ValueError('VALID_DAG_REJECTED:'+str(seed)+v.detail)
        scales.append({'case':seed,'nodes':len(rec['nodes']),'core':len(rec['export']['nodes'])})
    stats={'schema':'agpm-m26-stress-v1','forged_rehashed_rejected':forged,
           'scale_graphs':len(scales),'max_nodes':max(z['nodes'] for z in scales),
           'large_graphs':scales,'finite_sampling_is_proof':False}
    print(f'M26_STRESS: PASS | forged_rehashed_rejected={forged} | scale_graphs={len(scales)} '
          f'max_nodes={stats["max_nodes"]} | NOT_MATHEMATICAL_PROOF')
    return stats
if __name__=='__main__':check()
