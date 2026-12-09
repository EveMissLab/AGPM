"""Generate deterministic M28 IR, untrusted Lean theorem source and audit index."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'vendor'))
from agpm_m28.formal_ir import transform,canonical
from agpm_m28.independent_checker import verify
from agpm_m28.lean_emitter import generate
CASES=ROOT/'fixtures/m26_exports'
IR=ROOT/'fixtures/formal_ir'
OUT=ROOT/'lean/AGPMFormalM28/Certificates'
INDEX=ROOT/'evidence/M28_REFERENCE_INDEX.json'

def build():
    IR.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    for old in IR.glob('*.json'):old.unlink()
    for old in OUT.glob('*.lean'):old.unlink()
    items=[];modules=[];cases=list(sorted(CASES.glob('*.json'),key=lambda p:p.name))
    if not cases:raise ValueError('MISSING_M26_EXPORT_FIXTURES')
    for path in cases:
        case_id=path.stem
        expo=json.loads(path.read_text(encoding='utf-8'))
        ir=transform(case_id,expo)
        chk=verify(ir,expo)
        if not chk.accepted:raise ValueError(case_id+':'+chk.detail)
        code=generate(ir,expo)
        (IR/(case_id+'.json')).write_bytes(canonical(ir))
        (OUT/(case_id+'.lean')).write_bytes(code.encode('utf-8'))
        modules.append('import AGPMFormalM28.Certificates.'+case_id)
        items.append({'case_id':case_id,'native':len(ir['native_leaf_contracts']),
                      'core_nodes':len(ir['nodes']), 'm26_status':ir['m26_python_status'],
                      'formal_status':'KERNEL_PENDING_NATIVE_CONDITIONAL',
                      'm26_export_sha256':expo['export_sha256'],
                      'ir_sha256':ir['ir_sha256'],
                      'lean_sha256':hashlib.sha256(code.encode('utf-8')).hexdigest()})
    lines=['-- Deterministic imports: Lean checks all generated theorem bodies.']+modules+['']
    (ROOT/'lean/AGPMFormalM28/Certificates.lean').write_bytes('\n'.join(lines).encode('utf-8'))
    obj={'schema':'agpm-m28-reference-index-v1',
         'parent_commit':'ebf6050e23c66a68442abcf76f1f8298049f68d3',
         'cases':items,
         'summary':{'cases':len(items),'closed_m26':sum(x['m26_status']=='CLOSED' for x in items),
                    'conditional_m26':sum(x['m26_status']=='CONDITIONAL' for x in items),
                    'core_nodes':sum(x['core_nodes'] for x in items),
                    'native_hypotheses':sum(x['native'] for x in items),
                    'kernel_executed':False}}
    INDEX.write_bytes(canonical(obj));return obj

if __name__=='__main__':
    print('M28_BUILD_REFERENCE:',build()['summary'])
