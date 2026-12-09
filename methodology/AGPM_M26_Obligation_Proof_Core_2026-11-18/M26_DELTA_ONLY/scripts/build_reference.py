"""Deterministic fixed M26 records, as independently replayable graph exports."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[0:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m26.producer import Builder
from agpm_m26.independent_checker import verify
from agpm_m26.export_checker import verify_export

PARENT=Path('/mnt/data/_m26_internal/AGPM_M25_Conditional_Semantic_Proof_Graph_2026-11-18/M25_DELTA_ONLY/evidence/M25_REFERENCE_GRAPHS.json')

def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf8')

def fixtures():
    source={}
    if PARENT.exists():
        arr=json.loads(PARENT.read_text('utf8'))['cases']
        for row in arr:
            if row['status']=='CERTIFIED':source[row['case']]=row['graph']
        for key,r in source.items():
            fn=ROOT/'fixtures/m25_native'/(key+'.json');fn.parent.mkdir(parents=True,exist_ok=True)
            fn.write_bytes(canon(r))
    else:
        for f in sorted((ROOT/'fixtures/m25_native').glob('*.json'),key=lambda p:p.name):
            source[f.stem]=json.loads(f.read_text('utf8'))
    if len(source)!=28:raise ValueError('M25_ACCEPTED_CASES_NOT_28')
    return source

def main():
    source=fixtures()
    allclosed=sorted(k for k,v in source.items() if v['proof_status']=='CLOSED')
    conditional=sorted(k for k,v in source.items() if v['proof_status']=='CONDITIONAL')
    if len(allclosed)!=24 or len(conditional)!=4:raise ValueError('M25_CLASSIFICATION_CHANGED')
    records=[]
    def submit(name,build_fn):
        b=Builder(name);root=build_fn(b);rec=b.finish(root)
        assert verify(rec).accepted,(name,verify(rec).detail)
        assert verify_export(rec['export']).accepted,name
        full=len(rec['nodes']);core=len(rec['export']['nodes'])
        records.append({'case':name,'receipt':rec,'summary':{'status':rec['proof_status'],
                        'full_nodes':full,'core_nodes':core,'pruned':full-core,
                        'assumptions':len(rec['assumption_ledger'])}})
    for i,name in enumerate(allclosed):
        def build(b,name=name,i=i):
            b.native('BASE',source[name])
            if i%4==0:
                b.native('ORPHAN',source[allclosed[(i+1)%24]])
                b.alias('NOISE','ORPHAN')
            b.alias('A','BASE')
            if i%3==0:
                b.alias('B','A');return 'B'
            return 'A'
        submit('M26_NATIVE_'+name,build)
    for i,name in enumerate(conditional):
        def build(b,name=name,i=i):
            b.native('SEED',source[name]);b.alias('J','SEED')
            if i%2==0:
                b.implies('DISCHARGED','J','SEED::H');return 'DISCHARGED'
            return 'J'
        submit('M26_SCOPED_'+name,build)
    for j in range(7):
        name1=allclosed[j];name2=allclosed[(j+7)%24]
        def build(b,name1=name1,name2=name2,j=j):
            b.native('A',source[name1]);b.native('B',source[name2]);b.conj('JOINT',['A','B'])
            if j%2==0:
                b.select('LEFT','JOINT',0);return 'LEFT'
            return 'JOINT'
        submit('M26_CROSS_CONJ_'+str(j),build)
    for j in range(5):
        name=[k for k in allclosed if source[k]['root_claim']['formula']['tag']=='literal'][j]
        def build(b,name=name,j=j):
            b.native('FACT',source[name]);f=b.sequents['FACT']['formula'];b.assume('H',f)
            b.implies('INTRO','H','H');b.mp('REAPPLY','INTRO','FACT')
            if j%2==0:
                b.concord('MATCH','REAPPLY','FACT');return 'MATCH'
            return 'REAPPLY'
        submit('M26_DISCHARGE_MP_'+str(j),build)
    for index,(length,junk) in enumerate(((64,128),(192,500),(384,750))):
        name=allclosed[index]
        def build(b,name=name,length=length,junk=junk):
            b.native('THM',source[name])
            curr='THM'
            for i in range(length):
                nxt='P'+str(i);b.alias(nxt,curr);curr=nxt
            b.native('SIDE',source[allclosed[(index+1)%24]])
            other='SIDE'
            for k in range(junk):
                nxt='Q'+str(k);b.alias(nxt,other);other=nxt
            return curr
        submit('M26_SCALE_'+str(index),build)
    counts={'cases':len(records),'closed':sum(r['summary']['status']=='CLOSED' for r in records),
            'conditional':sum(r['summary']['status']=='CONDITIONAL' for r in records),
            'full_nodes':sum(r['summary']['full_nodes'] for r in records),
            'core_nodes':sum(r['summary']['core_nodes'] for r in records),
            'pruned_nodes':sum(r['summary']['pruned'] for r in records),
            'max_full_nodes':max(r['summary']['full_nodes'] for r in records)}
    (ROOT/'evidence/M26_REFERENCE_RECEIPTS.json').write_bytes(canon({'schema':'agpm-m26-reference-v1','parent_commit':'947a6fe66ddb2b4a89751c7fc35e725d54c89c47','cases':records,'summary':counts}))
    (ROOT/'evidence/M26_CASE_INDEX.json').write_bytes(canon({'schema':'agpm-m26-case-index-v1','cases':[{'case':r['case'],**r['summary'],'receipt_sha256':r['receipt']['graph_sha256'],'export_sha256':r['receipt']['export']['export_sha256']} for r in records],'summary':counts}))
    print('M26_BUILD_REFERENCE: PASS |',counts)
    return counts
if __name__=='__main__':main()
