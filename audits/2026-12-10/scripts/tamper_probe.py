"""Tamper probe: mutate shipped certificates and confirm the checker rejects them.

Usage: PYTHONPATH=<methodology/src>;<M13 src>;<M15 src> python tamper_probe.py <methodology_root>
"""
import copy, json, sys
from pathlib import Path
R = Path(sys.argv[1])
out = []

# M1: flip EMPTY<->FULL claims, drop proof
from eml_t2a.agpm.m1_checker import verify_certificate
ev = json.loads((R / 'evidence/AGPM_M1_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
n = acc = 0
for k, c in ev['cases'].items():
    cert = c['certificate']
    for mut in ('flip', 'witness_shift'):
        t = copy.deepcopy(cert)
        if mut == 'flip':
            t['claim'] = {'EMPTY_PROVED': 'FULL_PROVED', 'FULL_PROVED': 'EMPTY_PROVED', 'WITNESS_PROVED': 'EMPTY_PROVED', 'UNKNOWN': 'FULL_PROVED'}[t['claim']]
        else:
            if not t.get('witness'):
                continue
            t['witness'] = [str(int(t['witness'][0].split('/')[0]) + 100), t['witness'][1]]
        n += 1
        acc += verify_certificate(t).accepted
out.append(('M1 mutated certificates accepted', acc, 'of', n))

# M8: flip claim between ALL_SOME and NO_PAIR
from eml_t2a.agpm.m8_checker import verify_m8_certificate
ev = json.loads((R / 'evidence/AGPM_M8_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
rows = ev.get('rows') or ev.get('cases')
n = acc = 0
for r in rows:
    cert = r['certificate']
    if cert['claim'] in ('ALL_BASE_SOME_REAL_FIBER_PROVED', 'ALL_BASE_NO_REAL_FIBER_PROVED'):
        t = copy.deepcopy(cert)
        t['claim'] = 'ALL_BASE_NO_REAL_FIBER_PROVED' if cert['claim'].startswith('ALL_BASE_SOME') else 'ALL_BASE_SOME_REAL_FIBER_PROVED'
        n += 1; acc += verify_m8_certificate(t).accepted
        t = copy.deepcopy(cert); t['source']['constraints'] = t['source']['constraints'][:-1] if t['source']['constraints'] else [{'coeffs': ['0', '0', '1'], 'bias': '-100', 'relation': 'lt'}]
        n += 1; acc += verify_m8_certificate(t).accepted
out.append(('M8 mutated certificates accepted', acc, 'of', n))

# M15: flip truth, and change one atom relation keeping the stored proof
from agpm_m15.independent_checker import verify as v15
import glob
ev = json.loads(Path(glob.glob(str(R / 'AGPM_M15_*/M15_DELTA_ONLY/evidence/M15_REFERENCE_RECEIPTS.json'))[0]).read_text(encoding='utf-8'))
items = ev.get('receipts') or ev.get('cases') or ev.get('records')
n = acc = 0
for it in items:
    rec = it.get('receipt', it)
    t = copy.deepcopy(rec); t['result']['truth'] = not t['result']['truth']
    n += 1; acc += bool(getattr(v15(t), 'accepted', False))
    t = copy.deepcopy(rec); a = t['source']['atoms'][0]
    a['relation'] = {'<': '>=', '<=': '>', '=': '!=', '!=': '=', '>=': '<', '>': '<='}[a['relation']]
    n += 1; acc += bool(getattr(v15(t), 'accepted', False))
out.append(('M15 mutated receipts accepted', acc, 'of', n))

# M13: perturb a Farkas multiplier
from agpm_m13.independent_checker import check as c13
ev = json.loads(Path(glob.glob(str(R / 'AGPM_M13_*/M13_DELTA_ONLY/evidence/M13_REFERENCE_RECEIPTS.json'))[0]).read_text(encoding='utf-8'))
n = acc = 0
for case in ev['cases']:
    rec = case['receipt']
    t = copy.deepcopy(rec)
    p = t['proof']
    if 'nonnegative_multipliers' in p:
        p['nonnegative_multipliers'][0] = str(int(p['nonnegative_multipliers'][0].split('/')[0]) + 1)
    elif 'row_multipliers' in p:
        p['row_multipliers'][0][0] = str(int(p['row_multipliers'][0][0].split('/')[0]) + 1)
    elif 'source_point' in p:
        p['source_point'][0] = str(int(p['source_point'][0].split('/')[0]) + 1000)
    else:
        t['claim'] = 'X'
    n += 1; acc += c13(case['source'], t).accepted
out.append(('M13 mutated receipts accepted', acc, 'of', n))
for o in out:
    print(*o)
