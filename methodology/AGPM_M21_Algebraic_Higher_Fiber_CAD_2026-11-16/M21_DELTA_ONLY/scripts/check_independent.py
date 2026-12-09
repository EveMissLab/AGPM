"""Independent checker replay of frozen M21 receipts (no producer import)."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m21.independent_checker import verify
from agpm_m20 import algebra as a

if __name__=='__main__':
    index=json.loads((ROOT/'evidence/M21_CASE_INDEX.json').read_text(encoding='utf-8'))
    doc=json.loads((ROOT/'evidence/M21_REFERENCE_RECEIPTS.json').read_text(encoding='utf-8'))
    if doc['schema']!='agpm-m21-reference-receipts-v1' or index['schema']!='agpm-m21-source-index-v1' or doc['counts']!=index['counts']:raise SystemExit('M21_EVIDENCE_SCHEMA_OR_COUNT_FALSE')
    seen=set();native=alg=0; cells=roots=0
    for c in doc['records']:
        if (c['group'],c['source_id']) in seen:raise SystemExit('M21_DUPLICATE')
        seen.add((c['group'],c['source_id']))
        if not a.typed_equal(c['receipt']['source'],c['source']):raise SystemExit('M21_SOURCE_NOT_CERTIFICATE_SOURCE')
        q=verify(c['receipt'])
        if not q.accepted:raise SystemExit('M21_INDEPENDENT_REJECTED: '+c['source_id']+' '+q.detail)
        if c['receipt']['route']=='M20_NATIVE':native+=1
        else:
            alg+=1
            cells+=sum(len(r['cells']) for r in c['receipt']['proof']['x_cells'])
            roots+=sum(v['kind']=='quadratic' for v in c['receipt']['proof']['critical_x_roots'])
    expected={(c['group'],c['source_id']) for c in index['cases'] if c['status']=='CERTIFIED'}
    if seen!=expected or native!=index['counts']['M20_NATIVE'] or alg!=index['counts']['ALGEBRAIC_LIFT'] or roots!=index['counts']['algebraic_critical_roots'] or cells!=index['counts']['two_dimensional_cells']:
        raise SystemExit('M21_EVIDENCE_NOT_EXHAUSTIVE')
    print(f'M21_INDEPENDENT: PASS | certified={len(seen)} | native_m20={native} | quadratic_field={alg} | algebraic_x_roots={roots} | new_route_cells={cells} | general_CAD=false')
