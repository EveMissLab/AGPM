"""Rebuild expected IR and Lean source in memory from *original* M26 proof cores."""
from __future__ import annotations
import sys,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m28.formal_ir import transform,canonical
from agpm_m28.lean_emitter import generate

def run():
    idx=json.loads((ROOT/'evidence/M28_REFERENCE_INDEX.json').read_text('utf-8'))
    count=0
    for item in idx['cases']:
        c=item['case_id'];source=json.loads((ROOT/'fixtures/m26_exports'/(c+'.json')).read_text('utf-8'))
        ir=transform(c,source)
        b=canonical(ir);code=generate(ir,source).encode('utf-8')
        if (ROOT/'fixtures/formal_ir'/(c+'.json')).read_bytes()!=b:raise ValueError('IR_REPLAY_DRIFT:'+c)
        if (ROOT/'lean/AGPMFormalM28/Certificates'/(c+'.lean')).read_bytes()!=code:raise ValueError('LEAN_REPLAY_DRIFT:'+c)
        if item['ir_sha256']!=ir['ir_sha256'] or item['lean_sha256']!=hashlib.sha256(code).hexdigest():raise ValueError('INDEX_DRIFT')
        count+=1
    print(f'M28_DETERMINISM: PASS | sources={count} | canonical_byte_identical=true | kernel_executed=false')
if __name__=='__main__':run()
