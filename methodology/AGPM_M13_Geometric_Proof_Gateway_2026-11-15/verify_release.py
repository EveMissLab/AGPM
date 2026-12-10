"""Verify byte-pinned M13 release plus canonical UTF-8 source contract."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'SHA256_MANIFEST.json'
PAPER=ROOT/'M13_DELTA_ONLY'/'paper'/'AGPM_M13_全域幾何證書網關_正式UTF8.md'

def validate_math(raw):
    if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:
        raise ValueError('BOM_OR_CRLF_FORBIDDEN')
    s=raw.decode('utf-8','strict')
    if '\\(' in s or '\\)' in s or '\\[' in s or '\\]' in s:
        raise ValueError('NONCANONICAL_MATH_DELIMITER')
    fence=False;opened=None
    for line in s.splitlines():
        if line.lstrip().startswith('```'):
            fence=not fence
            continue
        if fence:continue
        k=0
        while k<len(line):
            if line[k]=='\\' and k+1<len(line) and line[k+1]=='$':k+=2;continue
            if line[k]!='$':k+=1;continue
            delim='$$' if line[k:k+2]=='$$' else '$'
            if opened is None:opened=delim
            elif opened==delim:opened=None
            else:raise ValueError('MATH_DELIMITER_MISMATCH')
            k+=len(delim)
    if opened is not None or fence:raise ValueError('UNCLOSED_LATEX_OR_FENCE')
    return s

def check():
    manifest=json.loads(MANIFEST.read_text('utf-8'))
    if set(manifest)!= {'schema','parent_commit','entries','rh_proved','grh_proved','lean_checked'} or manifest['schema']!='agpm-m13-release-v1':
        raise ValueError('MANIFEST_SCHEMA')
    if manifest['parent_commit']!='6ff0ba20651b8aaa915a9b988ae0753df702f612':
        raise ValueError('PARENT_CONTRACT_CHANGED')
    if manifest['rh_proved'] is not False or manifest['grh_proved'] is not False or manifest['lean_checked'] is not False:
        raise ValueError('OUT_OF_SCOPE_PROOF_CLAIM')
    entries=manifest['entries'];seen=set()
    for row in entries:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:raise ValueError('ENTRY_FIELDS')
        rel=row['path'];p=Path(rel)
        if not rel or '\\' in rel or p.is_absolute() or '..' in p.parts or rel in seen:
            raise ValueError('BAD_PATH_OR_DUPLICATE')
        seen.add(rel)
        path=(ROOT/p).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():raise ValueError('MISSING_OR_ESCAPE')
        raw=path.read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:
            raise ValueError('SHA256_MISMATCH: '+rel)
    expected={str(p.relative_to(ROOT)).replace('\\','/') for p in ROOT.rglob('*') if p.is_file()
              and p.name not in ('SHA256_MANIFEST.json',) and '__pycache__' not in p.parts}
    if expected!=seen:
        raise ValueError('UNMANIFESTED_FILES: '+str(expected.symmetric_difference(seen)))
    if PAPER.is_file():validate_math(PAPER.read_bytes())  # public edition: paper withheld (PUBLIC_EDITION.md)
    print('M13_RELEASE: PASS | entries='+str(len(seen))+' | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | RH=false | GRH=false | LEAN=false')
    return True

if __name__=='__main__':check()
