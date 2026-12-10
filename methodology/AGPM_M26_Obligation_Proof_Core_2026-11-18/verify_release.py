"""M26 release validator: bytes, schema, manuscript, parent pin and source guards."""
from __future__ import annotations
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
D=ROOT/'M26_DELTA_ONLY'
MANIFEST=ROOT/'SHA256_MANIFEST.json'
sys.path[:0]=[str(D/'src'),str(D/'vendor'),str(D/'scripts')]
from agpm_m26.independent_checker import GUARDS,PARENT
from agpm_m24.semantics import typed_equal
from verify_parent import check as check_parent
from validate_canonical_math import check as check_math

def checked():
    j=json.loads(MANIFEST.read_text('utf8'))
    if type(j) is not dict or set(j)!={'schema','parent_commit','scope','execution_status','guards','files'}:
        raise ValueError('M26_MANIFEST_SCHEMA')
    if (j['schema']!='agpm-m26-obligation-proof-core-release-v1' or j['parent_commit']!=PARENT or
        j['scope']!='RESTRICTED_M25_NATIVE_OBLIGATION_DAG_FIXED_DEPENDENCY_CORE' or
        j['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY' or not typed_equal(j['guards'],GUARDS)):
        raise ValueError('M26_RELEASE_SCOPE_OR_HISTORY_PROMOTION')
    if check_parent()!=35:raise ValueError('PARENT_M25_PIN_CHECK_FAILED')
    listing=[]
    for p in sorted(ROOT.rglob('*'),key=lambda f:f.relative_to(ROOT).as_posix()):
        if not p.is_file():continue
        rel=p.relative_to(ROOT).as_posix()
        if rel=='SHA256_MANIFEST.json' or '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')):continue
        listing.append(rel)
    entries=j['files']
    if type(entries) is not list or len(entries)<80 or [row['path'] for row in entries]!=listing or len(listing)!=len(set(listing)):
        raise ValueError('M26_MANIFEST_MISSING_EXTRA_OR_WRONG_ORDER')
    text_files=0
    for row in entries:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:raise ValueError('M26_BAD_ROW')
        raw=(ROOT/row['path']).read_bytes()
        if type(row['bytes']) is not int or type(row['sha256']) is not str or len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:
            raise ValueError('M26_FILE_SHA_OR_SIZE_CHANGED:'+row['path'])
        if Path(row['path']).suffix in ('.md','.py','.json','.ps1','.txt'):
            raw.decode('utf8','strict')
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or (raw and not raw.endswith(b'\n')):
                raise ValueError('M26_UTF8_LF_POLICY:'+row['path'])
            text_files+=1
    docs=sorted(ROOT.rglob('*.md'),key=lambda p:p.relative_to(ROOT).as_posix())
    for p in docs:check_math(p)
    _paper=D/'paper/AGPM_M26_證明責任傳播假設解除完備性與跨域定理輸出契約_正式UTF8.md'
    if _paper.is_file() and _paper.stat().st_size<10000:  # public edition: paper withheld (PUBLIC_EDITION.md)
        raise ValueError('CANONICAL_PAPER_TOO_SHORT')
    return len(entries),text_files,len(docs)

if __name__=='__main__':
    n,t,m=checked()
    print(f'M26_RELEASE: PASS | entries={n} text={t} markdown={m} UTF8_CANONICAL_MATH=PASS SHA256=PASS '
          'M25_PARENT_PIN=PASS RH=false GRH=false BSD=false LEAN=false GENERAL_CAD=false GLOBAL_SHORTEST_PROOF=false')
