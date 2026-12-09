"""One-way frozen M17 unary y-affine -> M18 quadratic-with-c=0 input bridge.
M17 original verifier is run by M18 -FullHistory; this snapshot does not
claim that encoding automatically supplies a mathematical theorem.
"""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
M17_ROOT=Path(__file__).resolve().parents[3]/'AGPM_M17_Algebraic_Section_CAD_2026-11-16/M17_DELTA_ONLY'
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(M17_ROOT/'src'))
from agpm_m18.producer import status
from agpm_m18.independent_checker import verify
from agpm_m18.producer_free_json import canonical


def converted(src):
    t=json.loads(json.dumps(src))
    if src['schema']!='agpm-m16-vertical-affine-source-v1':raise ValueError('ORIGINAL_SCHEMA')
    t['schema']='agpm-m18-quadratic-fiber-source-v1'
    t['atoms']=[{'c':['0'],**v} for v in t['atoms']]
    return t


def generate(m17_delta_root=None):
    m17_delta=Path(m17_delta_root).resolve() if m17_delta_root else M17_ROOT
    sys.path.insert(0,str(m17_delta/'src'))
    from agpm_m17.independent_checker import verify as old_verify
    original=m17_delta/'evidence/M17_REFERENCE_RECEIPTS.json'
    original_raw=original.read_bytes()
    doc=json.loads(original_raw)
    entries=[]
    for item in doc['cases']:
        old=item['receipt'];v=old_verify(old)
        if not v.accepted:raise ValueError('M17_REFERENCE_INVALID '+item['case_id'])
        new=converted(old['source']);out=status(new)
        if out['status']=='CERTIFIED':
            if not verify(out['receipt']).accepted:raise ValueError('M18_TRANSLATION_FAILED '+item['case_id'])
            if out['receipt']['result']['truth']!=old['result']['truth']:raise ValueError('CROSS_SEMANTIC_ERROR '+item['case_id'])
        entries.append({'case_id':item['case_id'],
          'old_source_sha256':hashlib.sha256(canonical(old['source'])).hexdigest(),
          'original_receipt_sha256':hashlib.sha256(canonical(old)).hexdigest(),
          'source':old['source'],'old_truth':old['result']['truth'],
          'm18_status':out['status'],'m18_reason':out.get('reason'),
          'm18_truth':out.get('receipt',{}).get('result',{}).get('truth')})
    report={'schema':'agpm-m18-m17-bridge-v1','m17_upstream_commit':'d8072d78fc42c246f0e6783a4375d5195cbba778',
      'm17_evidence_sha256':hashlib.sha256(original_raw).hexdigest(),
      'status':'INPUT_ENCODING_AND_INDEPENDENT_VERDICT_PARITY_ONLY',
      'm17_original_verifier_executed_during_generation':True,
      'items':entries,'rh_proved':False,'general_cad':False}
    (ROOT/'references/M17_BRIDGE_SNAPSHOT.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode('utf8'))
    print('M18_M17_BRIDGE_GENERATED:',len(entries),'CERTIFIED:',sum(e['m18_status']=='CERTIFIED' for e in entries),'UNKNOWN:',sum(e['m18_status']=='UNKNOWN' for e in entries))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--m17-delta-root',default=None);opt=ap.parse_args()
    generate(opt.m17_delta_root)
