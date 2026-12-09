"""Independent acceptance from fixed source files, not producer claims."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.independent_checker import verify
from agpm_m18.producer import status
from agpm_m18.producer_free_json import strict_typed_equal as same


def run():
    data=json.loads((ROOT/'evidence/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
    unknown=json.loads((ROOT/'evidence/M18_UNKNOWN_RECEIPTS.json').read_text('utf8'))
    if data['schema']!='agpm-m18-reference-receipts-v1' or unknown['schema']!='agpm-m18-fail-closed-unknown-v1':raise ValueError('M18_REFERENCE_SCHEMA')
    ids=set();roots=cells=truths=0
    for item in data['cases']:
        sid=item['source_id']
        if sid in ids:raise ValueError('DUPLICATE_SOURCE_ID')
        ids.add(sid)
        src=json.loads((ROOT/'fixtures'/f'{sid}.json').read_text('utf8'))
        rec=item['receipt']
        if not same(rec['source'],src):raise ValueError('SOURCE_NOT_MATCHING_FIXTURE')
        verdict=verify(rec)
        if not verdict.accepted:raise ValueError(sid+': '+verdict.detail)
        roots+=len(rec['proof']['x_root_intervals'])
        cells+=sum(len(r['cells']) for r in rec['proof']['x_cells'])
        truths+=rec['result']['truth']
    for item in unknown['cases']:
        sid=item['source_id'];ids.add(sid)
        src=json.loads((ROOT/'fixtures'/f'{sid}.json').read_text('utf8'))
        r=status(src)
        if r['status']!='UNKNOWN' or r['reason']!=item['reason']:raise ValueError('WRONG_UNKNOWN_POLICY_'+sid)
        if item['status']!='UNKNOWN':raise ValueError('UNKNOWN_PROMOTED_TO_PROOF')
    actual={p.stem for p in (ROOT/'fixtures').glob('*.json')}
    if ids!=actual:raise ValueError('SOURCE_FILE_INVENTORY_MISMATCH')
    print(f'M18_INDEPENDENT: PASS | certified={len(data["cases"])} | UNKNOWN={len(unknown["cases"])} | critical_x_roots={roots} | two_dimensional_cells={cells} | true={truths} | standard_library_exact=true | general_CAD=false')
    return len(data['cases']),len(unknown['cases']),roots,cells

if __name__=='__main__':run()
