"""Build the exact, relative-POSIX-sorted release inventory; no file overwrites.

Manifest is committed last, excluded from its own file inventory.
"""
from __future__ import annotations
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'SHA256_MANIFEST.json'
GUARDS={
 'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
 'general_cad':False,'complete_multivariate_qe':False,'global_shortest_proof':False,
 'persistent_cache_without_replay':False,'hash_only_semantic_reuse':False,
 'unverified_changed_node_reuse':False,'arbitrary_kernel_migration':False,
 'all_graph_rewrites_supported':False,'sampling_is_proof':False,
 'global_incremental_optimality':False
}

def build():
    records=[]
    for p in sorted(ROOT.rglob('*'),key=lambda t:t.relative_to(ROOT).as_posix()):
        if not p.is_file():continue
        name=p.relative_to(ROOT).as_posix()
        if (name=='SHA256_MANIFEST.json' or '__pycache__' in name
            or name.endswith(('.pyc','.pyo','.DS_Store'))):continue
        raw=p.read_bytes()
        records.append({'path':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    m={'schema':'agpm-m27-incremental-proof-recertification-release-v1',
       'parent_commit':'dd59a03e62b0abeef12d71e389a4c4b92a2e69c4',
       'scope':'PINNED_M26_BASELINE_FULL_REPLAY_INCREMENTAL_AFTER_TYPED_DAG',
       'trust_epoch':'152dd9e5c27a15eff71955c731ec6c438cf6e653a0acca5042161e4a5eeec07c',
       'execution_status':'MODEL_CONTAINER_PRELOCAL_ONLY',
       'guards':GUARDS,'files':records}
    MANIFEST.write_text(json.dumps(m,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print('M27_BUILD_MANIFEST:',len(records),'entries')
    return len(records)
if __name__=='__main__':build()
