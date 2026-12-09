"""Deterministically rebuild every M22 proof candidate and independently check it.

This script does not edit AGPM / GitHub and is not an independent proof kernel.
"""
from __future__ import annotations
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m22.producer import status
from agpm_m22.independent_checker import verify
from agpm_m20.algebra import canonical


def make():
    data=[];meta=[]
    counts={'source_count':0,'certified':0,'unknown':0,'legacy_m21_native':0,
            'new_normalized':0,'algebraic_base_addresses':0,'fiber_roots':0,'two_dimensional_cells':0,
            'recovered_legacy_m21_unknown':0,'new_fixtures':0}
    prior_unknown={'CUBIC_FORALL_FALSE','CUBIC_REPEATED_GENERIC_UNKNOWN',
                   'QUARTIC_SHARED_GENERIC_UNKNOWN','UNSUPPORTED_CUBIC_X_CRITICAL'}
    for group in ('legacy','m22_new'):
        for path in sorted((ROOT/'fixtures'/group).glob('*.json'),key=lambda p:p.name):
            obj=json.loads(path.read_text('utf-8'))
            src,hints=(obj,None) if group=='legacy' else (obj['source'],obj['factor_hints'])
            if path.stem!=src['source_id']:raise ValueError('MISMATCH_SOURCE_NAME')
            ans=status(src,hints,prefer_new=(group!='legacy'))
            if ans['status']!='CERTIFIED':raise ValueError('M22_CASE_NOT_CERTIFIED: '+path.name+' '+repr(ans))
            rec=ans['receipt'];v=verify(rec)
            if not v.accepted:raise ValueError('CHECKER_REJECTED_GENERATOR: '+path.name+' '+v.detail)
            counts['certified']+=1
            if group=='m22_new':counts['new_fixtures']+=1
            if group=='legacy' and path.stem in prior_unknown:counts['recovered_legacy_m21_unknown']+=1
            if rec['route']=='M21_NATIVE':counts['legacy_m21_native']+=1
            else:
                counts['new_normalized']+=1
                pr=rec['proof']
                counts['algebraic_base_addresses']+=sum(x['kind']=='algebraic' for x in pr['critical_x_roots'])
                counts['fiber_roots']+=sum(len(x['fiber_root_intervals']) for x in pr['x_cells'])
                counts['two_dimensional_cells']+=sum(len(x['cells']) for x in pr['x_cells'])
            data.append({'id':src['source_id'],'group':group,'receipt':rec})
            meta.append({'id':src['source_id'],'group':group,'status':ans['status'],
                         'route':rec['route'],'truth':rec['result']['truth'],
                         'source_sha256':rec['source_sha256']})
    counts['source_count']=len(data)
    return data,meta,counts


def main():
    receipts,index,summary=make()
    (ROOT/'evidence/M22_REFERENCE_RECEIPTS.json').write_bytes(canonical({'schema':'agpm-m22-reference-receipts-v1','cases':receipts}))
    (ROOT/'evidence/M22_CASE_INDEX.json').write_bytes(canonical({'schema':'agpm-m22-case-index-v1','cases':index,'summary':summary,
      'rh_proved':False,'grh_proved':False,'bsd_proved':False,'general_cad':False}))
    print('M22_BUILD_REFERENCE: PASS | '+json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
