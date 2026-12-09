"""M17 real-world input parity, without importing M17's producer or checker.
M17 original independent checker is executed by M18 -FullHistory.
"""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.producer import status
from agpm_m18.independent_checker import verify
from agpm_m18.producer_free_json import canonical


def bridge(source):
    if source.get('schema')!='agpm-m16-vertical-affine-source-v1':raise ValueError('ORIGINAL_M17_SCHEMA')
    new=json.loads(json.dumps(source))
    new['schema']='agpm-m18-quadratic-fiber-source-v1'
    new['atoms']=[{'c':['0'],**atom} for atom in source['atoms']]
    return new


def run(repo_root=None):
    snapshot=json.loads((ROOT/'references/M17_BRIDGE_SNAPSHOT.json').read_text('utf8'))
    if snapshot['schema']!='agpm-m18-m17-bridge-v1' or snapshot['m17_upstream_commit']!='d8072d78fc42c246f0e6783a4375d5195cbba778':raise ValueError('M17_PIN')
    if repo_root is not None:
        base=Path(repo_root)/'AGPM_M17_Algebraic_Section_CAD_2026-11-16/M17_DELTA_ONLY/evidence/M17_REFERENCE_RECEIPTS.json'
        if not base.is_file() or hashlib.sha256(base.read_bytes()).hexdigest()!=snapshot['m17_evidence_sha256']:
            raise ValueError('M17_REFERENCE_NOT_PINNED')
    certified=unknown=0
    for row in snapshot['items']:
        if hashlib.sha256(canonical(row['source'])).hexdigest()!=row['old_source_sha256']:
            raise ValueError('OLD_SOURCE_BYTES_NOT_PINNED')
        result=status(bridge(row['source']))
        if result['status']!=row['m18_status']:
            raise ValueError('M18_BACKWARD_COMPATIBILITY_STATUS_CHANGE')
        if result['status']=='CERTIFIED':
            if not verify(result['receipt']).accepted or result['receipt']['result']['truth']!=row['old_truth'] or row['m18_truth']!=row['old_truth']:
                raise ValueError('M17_M18_SEMANTIC_DISAGREEMENT')
            certified+=1
        else:
            if row['m18_reason']!=result['reason'] or row['m18_truth'] is not None:raise ValueError('M18_FALSE_UNKNOWN')
            unknown+=1
    if len(snapshot['items'])!=56 or certified!=55 or unknown!=1:raise ValueError('M17_BRIDGE_EXPECTED_INVENTORY')
    print('M18_M17_BRIDGE: PASS | original_cases=56 | new_certified=55 | restricted_unknown=1 | m17_truth_parity=55/55 | native_original_checker_replay=REQUIRES_FULL_HISTORY')
    return certified,unknown

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo-root');args=parser.parse_args()
    run(args.repo_root)
