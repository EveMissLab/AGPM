"""M16 exact release bytes checker; no implication of formal proof correctness."""
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parent
SCHEMA='agpm-m16-add-only-sha256-v1'
PARENT='cc696fda121b3dd6aa5a0e0fcb7b703eebb1908c'
GUARDS={'rh_proved':False,'grh_proved':False,'bsd_proved':False,
        'lean_coq_checked':False,'full_bivariate_cad':False,
        'general_multivariate_qe':False}

def math_validation(text):
    # Literal fenced code and inline code are not mathematical source.
    scrub=re.sub(r'(?ms)^```[^\n]*\n.*?^```[^\n]*$', '', text)
    scrub=re.sub(r'`[^`\n]*`','',scrub)
    if re.search(r'\\\(|\\\)|\\\[|\\\]',scrub):
        raise ValueError('NONCANONICAL_MATH_DELIMITER')
    state=0;index=0
    while index<len(scrub):
        if scrub[index]=='\\':index+=2;continue
        if scrub[index]=='$':
            if scrub.startswith('$$',index):
                if state==1:raise ValueError('DISPLAY_INSIDE_INLINE')
                state=0 if state==2 else 2
                index+=2;continue
            if state==2:raise ValueError('INLINE_INSIDE_DISPLAY')
            state=0 if state==1 else 1
        index+=1
    if state:raise ValueError('UNCLOSED_MATH_DELIMITER')

def verify():
    manifest=json.loads((ROOT/'SHA256_MANIFEST.json').read_text('utf-8'))
    if type(manifest) is not dict or set(manifest)!={'schema','parent_commit','entries','scope_guards','upstream_repository'}:
        raise ValueError('MANIFEST_SCHEMA')
    if manifest['schema']!=SCHEMA or manifest['parent_commit']!=PARENT:
        raise ValueError('PARENT_OR_SCHEMA')
    if manifest['scope_guards']!=GUARDS or any(type(v) is not bool for v in manifest['scope_guards'].values()):
        raise ValueError('GUARDS_INVALID')
    if manifest['upstream_repository']!='kakon77777-commits/AGPM':raise ValueError('REPO_ID')
    observed={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*')
              if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!='SHA256_MANIFEST.json'}
    claimed=set()
    for row in manifest['entries']:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:raise ValueError('ROW_SCHEMA')
        rel=row['path'];q=Path(rel)
        if not rel or type(rel) is not str or rel.startswith('/') or '\\' in rel or rel!=q.as_posix() or '..' in q.parts:
            raise ValueError('UNSAFE_PATH')
        if rel in claimed:raise ValueError('DUPLICATE_PATH')
        claimed.add(rel)
        p=ROOT/rel;raw=p.read_bytes()
        if (type(row['bytes']) is not int or type(row['sha256']) is not str or len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']):
            raise ValueError('BYTES_OR_SHA256_MISMATCH_'+rel)
        if p.suffix in ('.md','.py','.ps1','.json','.txt'):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw:raise ValueError('NONCANONICAL_UTF8_LF_'+rel)
            text=raw.decode('utf-8')
            if p.suffix=='.md':math_validation(text)
    if claimed!=observed:raise ValueError('MISSING_OR_UNLISTED_FILES_'+str(sorted(claimed^observed)))
    print(f'M16_RELEASE: PASS | entries={len(claimed)} | UTF8_CANONICAL_MATH=PASS | SHA256=PASS | RH=false | GRH=false | BSD=false | LEAN=false | GENERAL_CAD=false')
    return len(claimed)

if __name__=='__main__':verify()
