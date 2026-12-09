"""Replay original M18 checker on its own 38 receipts, compare all 41 cases."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.independent_checker import verify as old_verify
from agpm_m19.independent_checker import verify as new_verify

def main():
    old=json.loads((ROOT/'references/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
    unknown=json.loads((ROOT/'references/M18_UNKNOWN_RECEIPTS.json').read_text('utf8'))
    new=json.loads((ROOT/'evidence/M19_REFERENCE_RECEIPTS.json').read_text('utf8'))
    byname={row['source_id']:row['receipt'] for row in new['cases']}
    if len(byname)!=len(new['cases']):raise ValueError('DUPLICATE_NEW_SOURCE_ID')
    certified=[]
    for row in old['cases']:
        name=row['source_id'];rr=row['receipt'];original=old_verify(rr)
        if not original.accepted:raise ValueError('M18_ORIGINAL_REJECTED '+name+' '+original.detail)
        if name not in byname or not new_verify(byname[name]).accepted:raise ValueError('M19_BRIDGE_MISSING '+name)
        if rr['result']['truth']!=byname[name]['result']['truth'] or rr['source']!=byname[name]['source']:
            raise ValueError('M18_M19_TRUTH_NOT_PRESERVED '+name)
        certified.append(name)
    if len(certified)!=38:raise ValueError('WRONG_ORIGINAL_CERT_COUNT')
    resolved=[]
    for item in unknown['cases']:
        name=item['source_id']
        if item['status']!='UNKNOWN' or name not in byname:raise ValueError('M18_UNKNOWN_NOT_RECOGNIZED')
        if not new_verify(byname[name]).accepted:raise ValueError('M18_UNKNOWN_STILL_UNRESOLVED')
        resolved.append(name)
    if len(resolved)!=3 or len(set(certified+resolved))!=41:raise ValueError('M18_SOURCE_INVENTORY_MISMATCH')
    print('M19_M18_BRIDGE: PASS | M18-original-checker=38/38 | old_truth_parity=38/38 | old_UNKNOWN_newly_certified=3/3 | M18_sources_total=41')
if __name__=='__main__':main()
