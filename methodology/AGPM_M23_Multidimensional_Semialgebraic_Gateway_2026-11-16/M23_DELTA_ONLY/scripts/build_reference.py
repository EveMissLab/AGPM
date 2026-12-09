"""Deterministic M23 fixture/evidence build; --check never writes source files."""
from __future__ import annotations
import argparse,json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m23 import poly as p
from agpm_m23.producer import status
from agpm_m23.independent_checker import verify
from fractions import Fraction as F


def cases():
    raw=[]
    def collect(name,n,mode,z,baserange,grid,zrows,bases=(),witness=None):
        src={'schema':p.SCHEMA,'source_id':name,'base_axes':baserange,'grid_axes':grid,
             'z_interval':z,'base_atoms':[{'p':p.enc(f),'op':op} for f,op in bases],
             'z_atoms':[{'a':p.enc(a),'b':p.enc(b),'op':op} for a,b,op in zrows]}
        raw.append({'source':src,'mode':mode,'witness':witness})
    def ring(n):
        one=p.const(n,1);zero={}
        xs=[]
        for j in range(n):xs.append({tuple(1 if k==j else 0 for k in range(n)):F(1)})
        return one,zero,xs
    for n in (2,3):
        one,zero,xs=ring(n)
        q=p.const(n,2);x=xs[0];y=xs[1]
        square=p.add(p.mul(x,x),p.mul(y,y))
        if n==3:square=p.add(square,p.mul(xs[2],xs[2]))
        axes=[['-1','1']]*n;grid=[['-1','0','1']]*n
        # Case-split projection, no base-global truth asserted.
        collect(f'PROJECT_SIGN_SPLIT_{n}D',n,'PROJECT',['-2','3'],axes,grid,
                [(x,p.scale(one,-1),'lt'),(p.scale(y,-1),zero,'le')])
        collect(f'PROJECT_ZERO_COEFF_{n}D',n,'PROJECT',['0','2'],axes,grid,
                [(zero,p.scale(one,-1),'lt'),(x,p.scale(y,-1),'le')],[(square,'le')])
        collect(f'PROJECT_ONLY_BASE_{n}D',n,'PROJECT',['0','2'],axes,grid,[],[(p.sub(square,p.const(n,4)),'le')])
        collect(f'INCLUDE_QUADRATIC_{n}D',n,'GLOBAL_INCLUDED',['0','6'],axes,grid,
                [(p.scale(one,-1),square,'lt'),(one,p.scale(one,-5),'lt')])
        collect(f'INCLUDE_CONSTANT_{n}D',n,'GLOBAL_INCLUDED',['0','4'],axes,grid,
                [(p.scale(one,-1),one,'le'),(one,p.scale(one,-3),'le')])
        collect(f'INCLUDE_SEMIALG_BASE_{n}D',n,'GLOBAL_INCLUDED',['0','6'],axes,grid,
                [(p.scale(one,-1),square,'lt')],[(p.sub(square,p.const(n,4)),'le')])
        collect(f'DISJOINT_INCONSISTENT_{n}D',n,'GLOBAL_DISJOINT',['0','6'],axes,grid,
                [(p.scale(one,-1),p.add(x,p.const(n,2)),'le'),
                 (one,p.scale(p.add(x,one),-1),'le')])
        collect(f'DISJOINT_BASE_{n}D',n,'GLOBAL_DISJOINT',['0','2'],axes,grid,
                [(one,p.scale(one,-2),'le')],[(p.add(square,p.const(n,4)),'le')])
        collect(f'UNIFORM_CROSSING_{n}D',n,'UNIFORM_WITNESS',['-2','2'],axes,grid,
                [(x,zero,'le'),(p.scale(y,-1),zero,'le')],witness='0')
        collect(f'UNIFORM_CURVED_{n}D',n,'UNIFORM_WITNESS',['-2','3'],axes,grid,
                [(p.scale(one,-1),p.sub(square,p.const(n,4)),'lt')],witness='1')
        collect(f'POINT_NONLINEAR_{n}D',n,'SOURCE_WITNESS',['-2','3'],axes,grid,
                [(p.scale(one,-1),p.sub(square,p.const(n,4)),'lt')],witness=['1/2']*n+['1'])
        collect(f'POINT_ZERO_FIBER_{n}D',n,'SOURCE_WITNESS',['0','1'],axes,grid,
                [(zero,p.sub(square,p.const(n,5)),'lt')],witness=['0']*n+['0'])
        collect(f'UNKNOWN_CROSSING_{n}D',n,'GLOBAL_INCLUDED',['0','1'],axes,grid,
                [(p.scale(one,-1),x,'lt')])
        collect(f'UNKNOWN_MIXED_BASE_{n}D',n,'GLOBAL_DISJOINT',['0','2'],axes,grid,
                [(one,p.scale(one,-1),'lt')],[(x,'le')])
    # Six additional strict/nonstrict boundary, multiplier and grid cases.
    n=2;one,zero,(x,y)=ring(n)
    axes=[['0','2'],['0','2']];grid=[['0','1','2'],['0','1','2']]
    collect('INCLUDE_TANGENT_CLOSED',n,'GLOBAL_INCLUDED',['0','3'],axes,grid,
            [(p.scale(one,-1),one,'le'),(one,p.scale(one,-1),'le')])
    collect('DISJOINT_TANGENT_OPEN',n,'GLOBAL_DISJOINT',['0','3'],axes,grid,
            [(p.scale(one,-1),one,'lt'),(one,p.scale(one,-1),'le')])
    collect('INCLUDE_VAR_POSITIVE',n,'GLOBAL_INCLUDED',['0','3'],axes,grid,
            [(p.add(p.mul(x,x),p.const(n,2)),p.scale(one,-3),'le')])
    collect('INCLUDE_3_BRANCHES',n,'GLOBAL_INCLUDED',['0','3'],axes,grid,
            [(one,p.scale(one,-2),'le'),(p.scale(one,-1),one,'le'),(zero,p.scale(one,-1),'lt')])
    collect('PROJECT_DEGENERATE_ZERO_Z',n,'PROJECT',['0','3'],axes,grid,
            [(zero,zero,'le')])
    collect('UNIFORM_BOUNDARY_INCLUSIVE',n,'UNIFORM_WITNESS',['0','3'],axes,grid,
            [(one,zero,'le'),(p.scale(one,-1),zero,'le')],witness='0')
    return sorted(raw,key=lambda z:z['source']['source_id'])


def data():
    fixtures=cases();receipts=[];index=[]
    for obj in fixtures:
        s=obj['source']; name=s['source_id'];mode=obj['mode'];w=obj['witness']
        response=status(s,mode,w)
        if response['status']=='CERTIFIED':
            v=verify(response['receipt'])
            if not v.accepted:raise ValueError('CHECKER_REJECTED_GENERATOR: '+name+' '+v.detail)
            receipts.append({'source_id':name,'receipt':response['receipt']})
        elif response['status']!='UNKNOWN':raise ValueError('BAD_FIXTURE:'+name+':'+str(response))
        index.append({'source_id':name,'mode':mode,'status':response['status'],'reason':response.get('reason'),
                      'source_sha256':p.sha(s)})
    return fixtures,{'schema':'agpm-m23-fixed-receipts-v1','items':receipts}, {'schema':'agpm-m23-case-index-v1','cases':index}


def run(check):
    fixtures,receipts,index=data()
    output={ROOT/'fixtures'/f"{x['source']['source_id']}.json":p.encoded(x) for x in fixtures}
    output[ROOT/'evidence/M23_REFERENCE_RECEIPTS.json']=p.encoded(receipts)
    output[ROOT/'evidence/M23_CASE_INDEX.json']=p.encoded(index)
    for path,blob in sorted(output.items(),key=lambda t:t[0].as_posix()):
        if check:
            if not path.is_file() or path.read_bytes()!=blob:raise ValueError('DETERMINISM_MISMATCH:'+path.name)
        else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(blob)
    accept=sum(x['status']=='CERTIFIED' for x in index['cases'])
    unknown=len(index['cases'])-accept
    print(f'M23_FIXED: PASS | fixtures={len(fixtures)} | certificates={accept} | UNKNOWN={unknown} | byte-identical={check}')
    return accept,unknown

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    run(args.check)
