"""Producer-free verification of the W16 receipt. No M1 or W16 producer imports."""
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_checker import verify,digest


def run(path=None):
    target=Path(path) if path else ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json'
    obj=json.loads(target.read_text('utf-8'))
    required={'schema','parent_w15_replay_sha256','total_paths','pairwise_excluded',
              'dual_excluded','closed_liftable','profiles','w15_parent_replayed_here',
              'deterministic_rounding_tie_break_proved','new_area_improvement_proved',
              'global_moser_optimum_proved','native_cad_or_lean_checked'}
    if type(obj) is not dict or set(obj)!=required or obj['schema']!='agpm-moser-w16-reference-replay-v1':
        raise RuntimeError('W16 reference schema invalid')
    if (obj['parent_w15_replay_sha256']!='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
        or (obj['total_paths'],obj['pairwise_excluded'],obj['dual_excluded'],obj['closed_liftable'])!=(1089,364,48,677)
        or any(obj[k] is not False for k in ('w15_parent_replayed_here',
            'deterministic_rounding_tie_break_proved','new_area_improvement_proved',
            'global_moser_optimum_proved','native_cad_or_lean_checked'))):
        raise RuntimeError('W16 scope or count untrusted')
    records=obj['profiles']
    if type(records) is not list or len(records)!=2 or [r.get('id') for r in records]!=[
        'complete_closed_sample_fibers','budget_40_closed_sample_fibers']:
        raise RuntimeError('W16 profile IDs/count invalid')
    for row in records:
        if type(row) is not dict or set(row)!=set(('id','certificate','check')):
            raise RuntimeError('W16 profile schema invalid')
        cert=row['certificate'];check=verify(cert)
        if (not check.accepted or row['id']!=cert['source']['id'] or
            row['check']!={'accepted':True,'verdict':check.verdict,'detail':check.detail}):
            raise RuntimeError('W16 source proof rejected: '+check.detail)
    print('RECEIPT_SHA256:',digest(obj))
    print('RESULT: PASS | W16 two producer-free constructive closed-square lift profiles; W15 parent replay is separate')
    return obj

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input');a=p.parse_args();run(a.input)
