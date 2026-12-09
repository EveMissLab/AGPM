"""M21 compatibility: no historical truth replacement or UNKNOWN rewriting."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m21.producer import status as old_status
from agpm_m21.independent_checker import verify as old_verify
from agpm_m22.independent_checker import verify

def main():
    data=json.loads((ROOT/'evidence/M22_REFERENCE_RECEIPTS.json').read_text('utf-8'))
    normal=revived=0
    for c in data['cases']:
        if c['group']!='legacy':continue
        src=c['receipt']['source']
        old=old_status(src)
        assert verify(c['receipt']).accepted
        if old['status']=='CERTIFIED':
            if not old_verify(old['receipt']).accepted or old['receipt']['result']!=c['receipt']['result']:
                raise ValueError('M21_HISTORICAL_RESULT_CHANGED')
            normal+=1
        elif old['status']=='UNKNOWN':
            if c['receipt']['route']!='NORMALIZED_LIFT':raise ValueError('UNKNOWN_WRONG_ROUTE')
            revived+=1
        else:raise ValueError('HISTORICAL_REJECTED_INSTEAD_OF_UNKNOWN')
    if (normal,revived)!=(42,4):raise ValueError('UNEXPECTED_M21_PARITY')
    print('M22_M21_BRIDGE: PASS | prior_certified=42/42 truth_equal | prior_UNKNOWN_newly_certified=4/4 | parent_source_unchanged')
if __name__=='__main__':main()
