"""Independent certificate replay: no M25 producer imported."""
from __future__ import annotations
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m25.independent_checker import verify

def run():
    j=json.loads((ROOT/'evidence/M25_REFERENCE_GRAPHS.json').read_text(encoding='utf-8'))
    if j['schema']!='agpm-m25-reference-graphs-v1' or len(j['cases'])!=31:
        raise ValueError('BAD_EVIDENCE_FORMAT')
    counters={'CLOSED':0,'CONDITIONAL':0,'UNKNOWN':0}
    for row in j['cases']:
        if row['status']=='CERTIFIED':
            rec=row['graph'];v=verify(rec)
            if not v.accepted or rec['graph_id']!=row['case']:
                raise ValueError('M25_INDEPENDENT_REJECT:'+row['case']+':'+v.detail)
            counters[v.status]+=1
        elif row['status']=='UNKNOWN':
            if row.get('graph') is not None:raise ValueError('UNKNOWN_SHOULD_NOT_HAVE_GRAPH')
            counters['UNKNOWN']+=1
        else:raise ValueError('UNEXPECTED_RECORD_STATUS')
    if counters!={'CLOSED':24,'CONDITIONAL':4,'UNKNOWN':3}:
        raise ValueError('BASELINE_COUNTS_CHANGED:'+str(counters))
    print('M25_INDEPENDENT: PASS | cases=31 | closed=24 | conditional=4 | UNKNOWN=3 | M13_M15_M22_M24=true | general_CAD=false')
    return counters
if __name__=='__main__':run()
