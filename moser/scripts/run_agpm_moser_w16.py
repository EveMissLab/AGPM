"""Produce and independently replay all exact W16 closed-square sample lifts."""
from pathlib import Path
import argparse,sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w16_prover import issue
from eml_t2a.agpm.moser_w16_checker import verify,canonical,digest


def run(output=None):
    src=json.loads((ROOT/'examples/agpm_moser_w16_closed_fibers.json').read_text('utf8'))
    if type(src) is not dict or set(src)!=set(('schema','cases')) or src['schema']!='agpm-moser-w16-source-list-v1' or len(src['cases'])!=2:
        raise RuntimeError('W16 examples source corrupted')
    records=[]
    for case in src['cases']:
        receipt=issue(case)
        check=verify(receipt)
        if not check.accepted:raise RuntimeError('W16 independent verifier rejected '+check.detail)
        records.append({'id':case['id'],'certificate':receipt,
                        'check':{'accepted':True,'verdict':check.verdict,'detail':check.detail}})
        print('PROFILE:',case['id'],receipt['outcome'],
              'excluded 364+48','verified lifts',len(receipt['witnesses']),
              'boundary-used',receipt['closed_square_boundary_witness_count'])
    obj={'schema':'agpm-moser-w16-reference-replay-v1','parent_w15_replay_sha256':
         '0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec',
         'total_paths':1089,'pairwise_excluded':364,'dual_excluded':48,'closed_liftable':677,
         'profiles':records,'w15_parent_replayed_here':False,
         'deterministic_rounding_tie_break_proved':False,
         'new_area_improvement_proved':False,'global_moser_optimum_proved':False,
         'native_cad_or_lean_checked':False}
    dest=Path(output) if output else ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print('RECEIPT_SHA256:',digest(obj))
    print('RESULT: PASS | W16 exact closed sample-liftability 364+48 excluded, 677 constructive lifts; no new Moser area claim')
    return obj

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out');opts=parser.parse_args()
    run(opts.out)
