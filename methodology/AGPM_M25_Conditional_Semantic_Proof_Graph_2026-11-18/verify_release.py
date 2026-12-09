"""Read-only, cross-platform deterministic M25 release validator."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
D=ROOT/'M25_DELTA_ONLY'
MANIFEST=ROOT/'SHA256_MANIFEST.json'


def checked():
    j=json.loads(MANIFEST.read_text('utf-8'))
    if type(j) is not dict or set(j)!={'schema','parent_commit','scope','execution_status','guards','files'}:
        raise ValueError('M25_MANIFEST_SCHEMA')
    if (j['schema']!='agpm-m25-conditional-semantic-graph-release-v1'
        or j['parent_commit']!='46144a6bcf695b1b91702a38b354898630812162'
        or j['scope']!='RESTRICTED_M13_M15_M22_M24_TYPED_CONDITIONAL_PROOF_DAG'
        or j['execution_status']!='MODEL_CONTAINER_PRELOCAL_ONLY'):
        raise ValueError('M25_RELEASE_STATUS_OR_SCOPE_PROMOTION')
    sys.path[:0]=[str(D/'src'),str(D/'vendor'),str(D/'scripts')]
    from agpm_m25.independent_checker import GUARDS
    from agpm_m24.semantics import typed_equal
    if not typed_equal(j['guards'],GUARDS):raise ValueError('M25_RESEARCH_GUARD_CHANGED')
    from verify_parent import check
    if check(None)[0]!=31:raise ValueError('PARENT_PIN_UNAVAILABLE')
    actual=[]
    for path in sorted(ROOT.rglob('*'),key=lambda p:p.relative_to(ROOT).as_posix()):
        if not path.is_file():continue
        rel=path.relative_to(ROOT).as_posix()
        if '__pycache__' in rel or rel.endswith(('.pyc','.pyo','.DS_Store')) or rel=='SHA256_MANIFEST.json':continue
        actual.append(rel)
    rs=j['files']
    if type(rs) is not list or len(rs)<70 or [z['path'] for z in rs]!=actual or len(actual)!=len(set(actual)):
        raise ValueError('M25_RELEASE_MISSING_OR_EXTRA_FILE')
    textn=0
    for row in rs:
        if type(row) is not dict or set(row)!={'path','bytes','sha256'}:
            raise ValueError('RELEASE_ROW_SHAPE')
        raw=(ROOT/row['path']).read_bytes()
        if (type(row['bytes']) is not int or type(row['sha256']) is not str
            or row['bytes']!=len(raw) or row['sha256']!=hashlib.sha256(raw).hexdigest()):
            raise ValueError('M25_FILE_SHA_OR_SIZE_MISMATCH:'+row['path'])
        if Path(row['path']).suffix in ('.md','.json','.py','.ps1','.txt'):
            if raw.startswith(b'\xef\xbb\xbf') or b'\r' in raw or (not raw.endswith(b'\n') and raw!=b''):
                raise ValueError('UTF8_LF_SOURCE_POLICY:'+row['path'])
            raw.decode('utf-8',errors='strict');textn+=1
    from validate_canonical_math import check as check_math
    mds=sorted(ROOT.rglob('*.md'),key=lambda p:p.relative_to(ROOT).as_posix())
    for p in mds:check_math(p)
    return len(rs),textn,len(mds)

if __name__=='__main__':
    a,b,c=checked()
    print(f'M25_RELEASE: PASS | entries={a} text={b} markdown={c} UTF8_CANONICAL_MATH=PASS SHA256=PASS M24_PARENT_PIN=PASS RH=false GRH=false BSD=false LEAN=false GENERAL_CAD=false')
