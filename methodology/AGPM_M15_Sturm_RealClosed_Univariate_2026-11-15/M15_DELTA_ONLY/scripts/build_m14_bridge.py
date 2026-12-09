"""Freeze selected M14 *source* fixtures and M15 independent adapter receipts."""
from pathlib import Path
import hashlib,json,sys,argparse
R=Path(__file__).resolve().parents[2];D=R/'M15_DELTA_ONLY'
sys.path.insert(0,str(D/'src'))
from agpm_m15.adapter_m14 import produce_bridge
from agpm_m15.adapter_checker import verify_bridge
from agpm_m15.producer import canon


# Optional original fixture path for local provenance refresh. Without it, use
# already pinned original-source snapshots, never claim new upstream validation.
M14=None
NAMES=['identity_nonnegative_halfline.json','unbounded_cubic.json','interval_preordering_product.json','weighted_global_sos.json','inclusion_counterexample.json','quadratic_disjoint.json','source_already_inconsistent.json','nonlinear_witness.json']

def run(original_dir=None):
    arr=[];bridges=[]
    frozen_path=D/'references'/'M14_SOURCE_SNAPSHOTS.json'
    snapshots=json.loads(frozen_path.read_text('utf-8')) if frozen_path.exists() else None
    for name in NAMES:
        if original_dir:
            raw=(Path(original_dir)/name).read_bytes()
            src=json.loads(raw)['source']
            item={'filename':name,'original_file_sha256':hashlib.sha256(raw).hexdigest(),
                  'm14_original_source':src}
        else:
            if snapshots is None:raise ValueError('NO_ORIGINAL_M14_FIXTURES_OR_FROZEN_SNAPSHOT')
            item=next((v for v in snapshots['records'] if v['filename']==name),None)
            if item is None:raise ValueError('SNAPSHOT_MISSING_'+name)
            src=item['m14_original_source']
        arr.append(item)
        bridge=produce_bridge(src)
        check=verify_bridge(bridge)
        if not check.accepted:raise ValueError(f'M14 ADAPTER {name}: {check}')
        bridges.append(bridge)
    (D/'references'/'M14_SOURCE_SNAPSHOTS.json').write_bytes(canon({'schema':'agpm-m15-m14-source-snapshots-v1','records':arr}))
    (D/'evidence'/'M15_M14_ADAPTER_RECEIPTS.json').write_bytes(canon({'schema':'agpm-m15-m14-adapter-suite-v1','records':bridges}))
    print('M15_M14_ADAPTER: PASS | independent binding=8/8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--m14-fixtures-dir',default=None)
    a=parser.parse_args()
    run(a.m14_fixtures_dir)
