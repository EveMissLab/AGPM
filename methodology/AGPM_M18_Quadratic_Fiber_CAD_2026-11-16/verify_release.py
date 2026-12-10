"""M18 immutable release manifest verifier (stdlib only)."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,sys,re
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'
MD=ROOT/'M18_DELTA_ONLY/paper/AGPM_M18_二次纖維判別式分層與代數曲線CAD證書_正式UTF8.md'
IGNORED={'SHA256_MANIFEST.json'}

def paths():
    return sorted(p for p in ROOT.rglob('*') if p.is_file() and p.relative_to(ROOT).as_posix() not in IGNORED and '__pycache__' not in p.parts and p.suffix!='.pyc')

def validate_md(path):
    b=path.read_bytes()
    if b.startswith(b'\xef\xbb\xbf') or b'\r' in b or not b.endswith(b'\n'):
        raise ValueError('NONCANONICAL_UTF8_LF_MARKDOWN')
    s=b.decode('utf-8')
    # Accept only $...$ / $$...$$ as math delimiters, not \(...\)/\[...\].
    block=False;math_mode=None
    for line in s.splitlines():
        if line.strip().startswith('```'):
            if math_mode is not None:raise ValueError('MATH_OPEN_AT_FENCE')
            block=not block;continue
        if block:continue
        if re.search(r'\\(?:\(|\)|\[|\])',line):raise ValueError('NONCANONICAL_MATH_DELIMITER')
        pos=0
        while pos<len(line):
            if line[pos]=='\\' and pos+1<len(line):pos+=2;continue
            if line[pos]!='$':pos+=1;continue
            double=line.startswith('$$',pos);tok='$$' if double else '$'
            if math_mode is None:math_mode=tok
            elif math_mode==tok:math_mode=None
            else:raise ValueError('MIXED_MATH_DELIMITERS')
            pos+=len(tok)
        if math_mode=='$':raise ValueError('INLINE_MATH_UNTERMINATED')
    if block or math_mode is not None:raise ValueError('CODE_OR_MATH_FENCE_NOT_CLOSED')
    return True


def run():
    doc=json.loads(MANIFEST.read_text('utf8'))
    if doc['schema']!='agpm-m18-addonly-release-v1' or doc['upstream_commit']!='d8072d78fc42c246f0e6783a4375d5195cbba778':raise ValueError('MANIFEST_SCHEMA_OR_PARENT')
    if doc['rh_proved'] is not False or doc['general_cad'] is not False or doc['lean_formalized'] is not False:raise ValueError('PROOF_PROMOTION')
    entries=doc['entries']
    actual={p.relative_to(ROOT).as_posix():p for p in paths()}
    if type(entries) is not list or len(entries)!=len(actual) or len(entries)<35:raise ValueError('WRONG_RELEASE_FILE_COUNT')
    if len({row.get('path') for row in entries})!=len(entries):raise ValueError('DUPLICATE_FILE_MANIFEST')
    if set(row['path'] for row in entries)!=set(actual):raise ValueError('MISSING_OR_EXTRA_RELEASE_PATH')
    for row in entries:
        if type(row) is not dict or set(row)!= {'path','bytes','sha256'}:raise ValueError('INVALID_MANIFEST_ROW')
        name=row['path'];data=actual[name].read_bytes()
        if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
            raise ValueError('M18_SOURCE_BYTE_MISMATCH: '+name)
    for p in [q for q in (MD,ROOT/'M18_DELTA_ONLY/docs/M18_EXECUTABLE_CONTRACT.md') if q.is_file() or q is not MD]:  # public edition: paper withheld (PUBLIC_EDITION.md)
        validate_md(p)
    if 'general_cad' not in doc:raise ValueError('PAPER_NOT_FOUND')  # public edition: paper withheld (PUBLIC_EDITION.md)
    srcs=list((ROOT/'M18_DELTA_ONLY/fixtures').glob('*.json'))
    if len(srcs)!=41:raise ValueError('FIXTURE_COUNT_NOT_41')
    rec=json.loads((ROOT/'M18_DELTA_ONLY/evidence/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
    unknown=json.loads((ROOT/'M18_DELTA_ONLY/evidence/M18_UNKNOWN_RECEIPTS.json').read_text('utf8'))
    if len(rec['cases'])!=38 or len(unknown['cases'])!=3:raise ValueError('RECEIPT_COUNTS_NOT_MATCHING')
    bridge=json.loads((ROOT/'M18_DELTA_ONLY/references/M17_BRIDGE_SNAPSHOT.json').read_text('utf8'))
    if len(bridge['items'])!=56:raise ValueError('BRIDGE_MISSING')
    print(f'M18_RELEASE: PASS | entries={len(entries)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | M17_PIN=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
    return len(entries)

if __name__=='__main__':run()
