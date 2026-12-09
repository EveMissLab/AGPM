from __future__ import annotations
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m28.independent_checker import verify
from agpm_m28.lean_emitter import generate
from agpm_m27.independent_checker import verify as verify_m27

def run():
    good=0;leaves=0;nodes=0;conditional=0
    for path in sorted((ROOT/'fixtures/m26_exports').glob('*.json'),key=lambda p:p.name):
        original=json.loads(path.read_text('utf-8'))
        ir=json.loads((ROOT/'fixtures/formal_ir'/path.name).read_text('utf-8'))
        verdict=verify(ir,original)
        if not verdict.accepted:raise ValueError(path.name+':'+verdict.detail)
        actual=(ROOT/'lean/AGPMFormalM28/Certificates'/(path.stem+'.lean')).read_text('utf-8')
        if actual!=generate(ir,original):raise ValueError('GENERATED_LEAN_SOURCE_DRIFT')
        good+=1;leaves+=len(ir['native_leaf_contracts']);nodes+=len(ir['nodes']);conditional+=ir['m26_python_status']=='CONDITIONAL'
    bridge=0
    for path in sorted((ROOT/'fixtures/m27_pairs').glob('*.json'),key=lambda p:p.name):
        rec=json.loads(path.read_text('utf-8'))
        v=verify_m27(rec)
        if not v.accepted:raise ValueError('M27_VERIFIER_REFUSED:'+v.detail)
        bridge+=1
    print(f'M28_INDEPENDENT: PASS | m26_exports={good} conditional_m26={conditional} '+
          f'native_unformalized={leaves} core_nodes={nodes} m27_native_replays={bridge} '+
          'kernel_executed=false general_CAD=false')
    return (good,nodes,leaves,bridge)
if __name__=='__main__':run()
