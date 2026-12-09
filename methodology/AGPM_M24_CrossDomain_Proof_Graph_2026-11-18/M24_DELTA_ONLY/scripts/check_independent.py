"""Read-only independent receipt replay. Neither generator nor cached verdict trusted."""
from __future__ import annotations
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m24.independent_checker import verify

def run():
    data=json.loads((ROOT/'evidence/M24_REFERENCE_GRAPHS.json').read_text('utf-8'))
    if data['schema']!='agpm-m24-reference-graphs-v1':raise ValueError('EVIDENCE_SCHEMA')
    rows=data['cases'];modes={};false=0
    for row in rows:
        graph=row['graph'];ver=verify(graph)
        if not ver.accepted:raise ValueError('M24_REJECT:'+row['case']+':'+ver.detail)
        if graph['graph_id']!=row['case']:raise ValueError('WRONG_CASE_ID')
        mode=graph['nodes'][1]['receipt']['mode'];modes[mode]=modes.get(mode,0)+1
        false+=(graph['root_claim']['value'] is False)
    composite=data['composite']
    if not verify(composite).accepted:raise ValueError('COMPOSITE_REJECT')
    print(f'M24_INDEPENDENT: PASS | cases={len(rows)} closed={len(rows)} composite=1 false_existential={false} modes={modes} general_CAD=false')
    return len(rows)
if __name__=='__main__':run()
