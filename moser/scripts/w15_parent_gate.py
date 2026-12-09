"""Pinned W14 original replay and full independent mathematical parent gate."""
from __future__ import annotations
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm.moser_w14_checker import verify,sha

PARENT_SHA='227683b464a98f2d64a6c18a5d1e12d10e7b79230fa6828296af24e9946c004f'
MAIN_SHA='eaac3378818fb7ac18b552d4c217ab2cdef743f4a8cb84c48d35ab09a5a6354e'

def check_parent():
    filepath=ROOT/'evidence/AGPM_MOSER_W14_REFERENCE_REPLAY.json'
    record=json.loads(filepath.read_text(encoding='utf8'))
    if (record.get('schema')!='agpm-moser-w14-reference-replay-v1' or
        sha(record)!=PARENT_SHA or
        record.get('pruned_paths')!=364 or record.get('retained_paths')!=725 or
        record.get('has_general_moser_optimum_proof') is not False or
        record.get('has_new_competitive_bound') is not False or
        record.get('parent_attestation_embedded') is not False):
        raise RuntimeError('W14 parent replay SHA or scope not canonical')
    profiles=record.get('profiles')
    if type(profiles) is not list or len(profiles)!=2 or [z.get('id') for z in profiles] != [
        'full_lipschitz_filtered_net','budget_40_lipschitz_filtered_prefix']:
        raise RuntimeError('W14 pinned profiles missing')
    for row in profiles:
        status=verify(row['certificate'])
        if not status.accepted or row['check']!={'accepted':True,'verdict':status.verdict,'detail':status.detail}:
            raise RuntimeError('W14 parent certificate independently rejected')
    main=profiles[0]['certificate']
    if sha(main)!=MAIN_SHA or main.get('outcome')!='CERTIFIED_W14_EXACT_PRUNED_SE2_FINITE_NET':
        raise RuntimeError('W14 main SHA/claim changed')
    print('PARENT: PASS | W14 original two profiles independently checked; SHA256',PARENT_SHA)
    return main

if __name__=='__main__':check_parent()
