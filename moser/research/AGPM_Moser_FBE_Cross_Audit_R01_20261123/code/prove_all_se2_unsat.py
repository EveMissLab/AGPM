"""Produce independent exact rational all-SE(2) non-placement certificates.

NOT a user-source replay. Uses pinned GitHub FBE-R00 exact hull and a new
independently generated EXACT length-one five-segment polyline.
Certifies each half-circle through a Cayley t in [-1,1] using strictly positive
quadratic Bernstein coefficients of a rational triple-of-facets Farkas cut.
"""
from __future__ import annotations
import json,sys,time
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'

def parse_point(raw):return (Q(raw[0]),Q(raw[1]))
def cross(x,y):return x[0]*y[1]-x[1]*y[0]
def dot(x,y):return x[0]*y[0]+x[1]*y[1]
def add(x,y):return x[0]+y[0],x[1]+y[1]
def mul(a,x):return a*x[0],a*x[1]

def canon(q):return f'{q.numerator}/{q.denominator}'

def prepare():
    hullraw=json.loads((DATA/'fbe_r00_hull_52e6856.json').read_text())
    hull=[parse_point(v) for v in hullraw['hull_vertices_exact']]
    arc=json.loads((DATA/'candidate_adversarial_unit_worm.json').read_text())
    pts=[parse_point(v) for v in arc['vertices']]
    assert len(hull)==11 and len(pts)==5
    # integer oriented facet normals (scaled 10,000), but rational facet offsets
    normals=[]; offsets=[]
    for a,b in zip(hull, hull[1:]+hull[:1]):
        dx=b[0]-a[0];dy=b[1]-a[1]
        assert dx*10000==(dx*10000).numerator and dy*10000==(dy*10000).numerator
        m=(int(dy*10000),int(-dx*10000))
        normals.append(m);offsets.append(dot(m,a))
    triples=[]
    for ids in combinations(range(len(normals)),3):
        i,j,k=ids; a,b,c=normals[i],normals[j],normals[k]
        weights=[cross(b,c),cross(c,a),cross(a,b)]
        if all(w<0 for w in weights):weights=[-w for w in weights]
        if min(weights)<=0:continue
        assert all(sum(weights[t]*normals[id_][m] for t,id_ in enumerate(ids))==0 for m in range(2))
        # gcd weights optional, choose no simplification
        triples.append((ids,weights))
    print('exact Farkas triangles:',len(triples))
    return hull,pts,normals,offsets,triples

def polynomial(ids,weights,verts,pts,normals,offsets,chart):
    A=B=C=Q(0)
    for i,w,vid in zip(ids,weights,verts):
        x,y=pts[vid];mx,my=normals[i]
        A+=w*(mx*x+my*y)
        B+=w*(-mx*y+my*x)
        C+=w*offsets[i]
    # epsilon=chart (chart +1 covers theta [-pi/2,pi/2], -1 covers [pi/2,3pi/2])
    eps=Q(chart)
    return (-eps*A-C, 2*eps*B, eps*A-C)

def bernstein(coeff,a,b):
    p2,p1,p0=coeff
    P=lambda x:p2*x*x+p1*x+p0
    v0=P(a);v2=P(b);mid=(a+b)/2;v1=2*P(mid)-(v0+v2)/2
    return v0,v1,v2

def witness_at(mid,chart,pts,normals,offsets,triples):
    co=(1-mid*mid)/(1+mid*mid);si=2*mid/(1+mid*mid)
    # use numerical score to rank triples, exact again for final selected
    coords=[(chart*(float(co*x)-float(si*y)),chart*(float(si*x)+float(co*y))) for x,y in pts]
    supports=[];pts_ids=[]
    for mx,my in normals:
        allvals=[mx*x+my*y for x,y in coords]
        arg=max(range(len(pts)),key=lambda i:allvals[i]);pts_ids.append(arg);supports.append(allvals[arg])
    strongest=[]
    for ids,lam in triples:
        scale=sum(lam);score=sum(float(lam[z])*(supports[i]-float(offsets[i])) for z,i in enumerate(ids))/scale
        strongest.append((score,ids,lam,[pts_ids[i] for i in ids]))
    strongest.sort(key=lambda x:x[0],reverse=True)
    return strongest


def produce(maxdepth=17):
    _,pts,N,H,triples=prepare()
    start=time.time();leaves=[]; stats={"branches":0,"maxdepth":0,"min_relative_b0_b1_b2":None}
    for mirror in (1,-1):
      curved=[(x,mirror*y) for x,y in pts]
      for chart in (1,-1):
        stack=[('',Q(-1),Q(1))]
        while stack:
            path,a,b=stack.pop();stats['branches']+=1
            mid=(a+b)/2
            choices=witness_at(mid,chart,curved,N,H,triples)
            selected=None
            for score,ids,weights,verts in choices[:12]:
                if score<=0:break
                coeff=polynomial(ids,weights,verts,curved,N,H,chart)
                bvals=bernstein(coeff,a,b)
                if min(bvals)>0:
                    selected=(ids,verts,bvals,score,weights)
                    break
            if selected:
                ids,verts,bern,score,weights=selected
                leaves.append({'mirror':mirror,'chart':chart,'binary_path':path,'facets':list(ids),'curve_vertices':verts})
                stats['maxdepth']=max(stats['maxdepth'],len(path))
            else:
                if len(path)>=maxdepth:
                    print('FAIL leaf',mirror,chart,path,float(a),float(b),'bestscore',choices[0][0]);raise RuntimeError('need more subdivision or new curve')
                stack.append((path+'1',mid,b));stack.append((path+'0',a,mid))
        print('chart completed',mirror,chart,'leaves',sum(v['chart']==chart and v['mirror']==mirror for v in leaves),'elapsed',round(time.time()-start,2),flush=True)
    cert={'schema':'agpm-moser-cross-audit-all-se2-unsat-v1','source_commit':'52e685637cc859ca5f9f4efd7ba26aca8807b7d4','source_hull':'data/fbe_r00_hull_52e6856.json','curve':'data/candidate_adversarial_unit_worm.json','proof_method':'full O(2) (+/- reflection) and SO(2) Cayley charts + exact balanced facet Farkas + positive quadratic Bernstein polynomial on dyadic intervals','charts':'+1 and -1 Cayley rotation t in [-1,1]','leaves':leaves,'stats':{'leaf_count':len(leaves),'max_depth':stats['maxdepth'],'maxdepth_limit':maxdepth}}
    path=DATA/'all_se2_unsat_certificate.json'
    path.write_text(json.dumps(cert,ensure_ascii=False,separators=(',',':'))+'\n')
    print('SUCCESS exact certificate produced',len(leaves),'maxdepth',stats['maxdepth'],'elapsed',round(time.time()-start,2),'seconds','bytes',path.stat().st_size)
    return cert

if __name__=='__main__':produce()
