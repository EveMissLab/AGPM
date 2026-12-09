#!/usr/bin/env python3
"""Standalone strict rational verifier, independent of the proposal/search modules.
No floats, scipy, numpy, AGPM imports, no trust in author-supplied proof summaries.
Checks the bundled immutable parent R03 ZIP, 19 old placements, new rational worm,
39-leaf full O(2) obstruction and exact 21-worm successor hull.
"""
from __future__ import annotations
import hashlib, json, sys, zipfile
from fractions import Fraction as Q
from pathlib import Path

PARENT_ZIP_SHA256='4e62c487732074177de4c3b7c06e355e4dc4a8c71ff933487abd61c19f51f9bb'
PARENT_BUNDLE_NAME='AGPM_Moser_FBE_R03_SelfContained_Reply_20261124/FBE_R03_SELFCONTAINED_BUNDLE.json'
CERT_SCHEMA='eml-agpm-moser-fbe-r04-independent-all-o2-v1'
PLACE_SCHEMA='eml-agpm-moser-fbe-r04-exact-21-curve-extension-v1'


def canonical_frac(text):
    assert isinstance(text,str) and text.count('/')==1, 'rational must be a/b canonical'
    v=Q(text)
    assert f'{v.numerator}/{v.denominator}'==text, 'noncanonical rational'
    return v


def vec(seq):
    assert type(seq) in (list,tuple) and len(seq)==2
    return (canonical_frac(seq[0]),canonical_frac(seq[1]))


def qstr(x):return f'{x.numerator}/{x.denominator}'
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def det(a,b):return a[0]*b[1]-a[1]*b[0]
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def mul(a,k):return (a[0]*k,a[1]*k)


def cayley(t):
    d=Q(1)+t*t
    r=((Q(1)-t*t)/d,2*t/d)
    assert dot(r,r)==1
    return r


def rot(v,dir):return (v[0]*dir[0]-v[1]*dir[1],v[0]*dir[1]+v[1]*dir[0])


def shape_curve(lengths,turns):
    assert len(lengths)>=1 and len(turns)==len(lengths)-1
    assert all(x>0 for x in lengths) and sum(lengths,Q(0))==Q(1)
    d=(Q(1),Q(0));vertices=[(Q(0),Q(0))];dirs=[]
    for i,l in enumerate(lengths):
        dirs.append(d)
        vertices.append(add(vertices[-1],mul(d,l)))
        if i<len(turns): d=rot(d,cayley(turns[i]))
    for i,l in enumerate(lengths):
        v=sub(vertices[i+1],vertices[i]);assert dot(v,v)==l*l
    return vertices,dirs


def signature(lengths,dirs):
    turn=[]
    for i in range(len(dirs)-1):turn.append((dot(dirs[i],dirs[i+1]),det(dirs[i],dirs[i+1])))
    sig1=(tuple(lengths),tuple(turn));sig2=(tuple(reversed(lengths)),tuple((c,-s) for c,s in reversed(turn)))
    return min(sig1,sig2)


def hull(points):
    pts=sorted(set(points))
    assert len(pts)>=3
    def cross3(o,a,b):return det(sub(a,o),sub(b,o))
    lo=[];hi=[]
    for p in pts:
        while len(lo)>=2 and cross3(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi)>=2 and cross3(hi[-2],hi[-1],p)<=0:hi.pop()
        hi.append(p)
    ans=lo[:-1]+hi[:-1]
    assert len(ans)>=3 and all(cross3(ans[i],ans[(i+1)%len(ans)],ans[(i+2)%len(ans)])>0 for i in range(len(ans)))
    return ans


def polyarea(vertices):return sum((det(vertices[i],vertices[(i+1)%len(vertices)]) for i in range(len(vertices))),Q(0))/2


def facets(vv):
    ff=[]
    for i,x in enumerate(vv):
        d=sub(vv[(i+1)%len(vv)],x);n=(d[1],-d[0]);b=dot(n,x)
        assert all(dot(n,p)<=b for p in vv)
        ff.append((n,b))
    return ff


def dyadic_bits(path):
    assert isinstance(path,str) and len(path)<30
    a,b=Q(-1),Q(1)
    for ch in path:
        m=(a+b)/2
        if ch=='0':b=m
        elif ch=='1':a=m
        else: raise AssertionError('invalid bit')
    return a,b


def quadratic_min(c,a,b):
    c0,c1,c2=c
    items=[(a,c0+c1*a+c2*a*a),(b,c0+c1*b+c2*b*b)]
    if c2>0:
        star=-c1/(2*c2)
        if a<star<b:items.append((star,c0+c1*star+c2*star*star))
    return min(items,key=lambda row:row[1])


def verify_parent(root):
    p=root/'parent/AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip'
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    assert digest==PARENT_ZIP_SHA256,'parent zip drift'
    with zipfile.ZipFile(p) as z:
        parent=json.loads(z.read(PARENT_BUNDLE_NAME))
    assert parent['guards']['all_W1_universality_of_K_fbe3_proved'] is False
    assert parent['guards']['exact_moser_convex_constant_alpha_c_solved'] is False
    old=[];shapes={};allpts=[];sigs=set()
    curves={c['curve_id']:c for c in parent['curve_suite_19']}
    assert len(curves)==19 and len(parent['curve_suite_19'])==19
    for cid,c in curves.items():
        L=[canonical_frac(s) for s in c['lengths']];T=[canonical_frac(s) for s in c['turn_params']]
        vv,dirs=shape_curve(L,T)
        assert vv==[vec(p) for p in c['vertices']]
        signature_value=signature(L,dirs)
        assert signature_value not in sigs, f'old SE(2) duplicate: {cid}'
        sigs.add(signature_value)
        shapes[cid]=(vv,L,T,signature_value)
    assert len(sigs)==19
    pp={p['curve_id']:p for p in parent['placements_19']}
    assert len(pp)==19
    for cid,p in pp.items():
        assert cid in shapes
        vr=shapes[cid][0];tr=vec(p['translation']);orient=cayley(canonical_frac(p['cayley_t']))
        placed=[add(rot(v,orient),tr) for v in vr]
        assert placed==[vec(p) for p in p['placed_vertices']],f'parent placement {cid}'
        allpts.extend(placed)
    h=hull(allpts)
    assert h==[vec(v) for v in parent['hull_vertices_exact']]
    assert polyarea(h)==canonical_frac(parent['hull_area_exact'])
    return parent,h,shapes,sigs,allpts,digest


def verify_certificate(cert,old_h):
    assert cert['schema']==CERT_SCHEMA
    assert cert['target_hull_vertices']==[[qstr(x),qstr(y)] for x,y in old_h]
    assert cert['parent_area_exact']==qstr(polyarea(old_h))
    guards=cert['guards']
    assert guards['all_O2_SE2_UNSAT_vs_parent_fbe_r03_proved'] is True
    assert all(guards[key] is False for key in ('unconditional_all_unit_curves_universality_of_new_hull_proved','global_Moser_minimum_proved','shape_uniqueness_proved'))
    L=[canonical_frac(x) for x in cert['worm_lengths']];T=[canonical_frac(x) for x in cert['worm_turn_params']]
    assert L==[Q(217,500),Q(85,500),Q(21,500),Q(177,500)]
    assert T==[Q(6,7),Q(6,13),Q(1,17)]
    verts,dirs=shape_curve(L,T)
    assert verts==[vec(p) for p in cert['worm_vertices_exact']]
    ff=facets(old_h)
    grouped={};min_eps=None
    for leaf in cert['leaves']:
        mu,sigma=leaf['mirror'],leaf['chart']
        assert type(mu)==int and mu in (1,-1) and type(sigma)==int and sigma in (1,-1)
        path=leaf['binary_path'];a,b=dyadic_bits(path)
        assert [qstr(a),qstr(b)]==leaf['orientation_interval']
        grouped.setdefault((mu,sigma),[]).append((a,b,path))
        idx=leaf['facets'];vi=leaf['curve_vertices']
        assert type(idx)==list and type(vi)==list and len(idx)==len(vi)==3
        assert len(set(idx))==3 and all(type(i)==int and 0<=i<len(ff) for i in idx)
        assert all(type(i)==int and 0<=i<len(verts) for i in vi)
        weights=[canonical_frac(s) for s in leaf['lambda_positive']]
        assert len(weights)==3 and all(x>0 for x in weights)
        sx=sum((weights[k]*ff[idx[k]][0][0] for k in range(3)),Q(0))
        sy=sum((weights[k]*ff[idx[k]][0][1] for k in range(3)),Q(0))
        assert sx==sy==0,'Farkas force should cancel translation'
        C0=C1=C2=Q(0)
        for k in range(3):
            ni,bi=ff[idx[k]];vx,vy=verts[vi[k]];vy*=mu;l=weights[k]
            A=ni[0]*vx+ni[1]*vy;B=2*(ni[1]*vx-ni[0]*vy)
            C0+=l*(sigma*A-bi)
            C1+=l*sigma*B
            C2+=l*(-sigma*A-bi)
        assert [qstr(j) for j in (C0,C1,C2)]==leaf['quadratic_coeff']
        x,m=quadratic_min((C0,C1,C2),a,b)
        assert m>0,'unsafe leaf'
        assert qstr(x)==leaf['minimum_at'] and qstr(m)==leaf['min_poly_positive']
        mass=sum((weights[k]*(abs(ff[idx[k]][0][0])+abs(ff[idx[k]][0][1])) for k in range(3)),Q(0))
        assert mass>0
        eps=m/(2*mass)
        assert qstr(eps)==leaf['robust_linf_eps']
        assert min_eps is None or eps>0
        min_eps=eps if min_eps is None else min(min_eps,eps)
    assert len(cert['leaves'])==cert['leaf_count']==39
    assert max(len(x['binary_path']) for x in cert['leaves'])==cert['maximum_depth']==7
    assert set(grouped)=={(1,1),(1,-1),(-1,1),(-1,-1)}
    for chart,ls in grouped.items():
        ls.sort();assert ls[0][0]==Q(-1) and ls[-1][1]==Q(1),chart
        for j in range(len(ls)-1):assert ls[j][1]==ls[j+1][0],f'{chart}: gap/overlap between {ls[j]} and {ls[j+1]}'
    assert min_eps==canonical_frac(cert['l_infinity_robust_expansion_bound'])
    assert min_eps>Q(1,6000),'robustness must exceed 1/6000'
    return verts,L,T,dirs,min_eps


def verify_placement(placement,cert,old_h,old_sigs,original_pts):
    assert placement['schema']==PLACE_SCHEMA
    assert placement['parent_area_exact']==qstr(polyarea(old_h))
    assert placement['parent_hull_vertices']==[[qstr(x),qstr(y)] for x,y in old_h]
    assert placement['guards']['exact_21_curve_placements_proved'] is True
    assert placement['guards']['universality_for_all_unit_curves_proved'] is False
    assert placement['guards']['optimal_area_proved'] is False
    L=[canonical_frac(x) for x in cert['worm_lengths']]
    T=[canonical_frac(x) for x in cert['worm_turn_params']]
    verts,_=shape_curve(L,T)
    new_ids=[cert['worm_id'],cert['worm_id']+'_Mirror']
    new=[(verts,L,T),(list((x,-y) for x,y in verts),L,[-t for t in T])]
    sigs=set(old_sigs);seen=set();all_pts=list(original_pts);new_pts=[]
    for c in placement['new_worm_placements']:
        cid=c['curve_id'];assert cid in new_ids and cid not in seen
        seen.add(cid);mu=c['mirror'];assert (mu==1)==(cid==cert['worm_id'])
        vv,L,TT=new[0 if mu==1 else 1]
        nv,ds=shape_curve(L,TT)
        assert vv==nv
        sig=signature(L,ds)
        assert sig not in sigs, f'non-independent new SE(2) form {cid}'
        sigs.add(sig)
        angle=cayley(canonical_frac(c['cayley_t']));shift=vec(c['translation'])
        placed=[add(rot(v,angle),shift) for v in vv]
        assert placed==[vec(v) for v in c['placed_vertices_exact']]
        all_pts.extend(placed);new_pts.append(placed)
    assert len(seen)==2 and len(sigs)==21
    new_h=hull(all_pts)
    assert new_h==[vec(v) for v in placement['new_hull_vertices']]
    aa=polyarea(new_h)
    assert aa==canonical_frac(placement['new_hull_area_exact'])
    assert polyarea(old_h)<aa<Q(223,71*12)<Q(11,42)
    for p in all_pts:
        assert all(det(sub(new_h[(i+1)%len(new_h)],new_h[i]),sub(p,new_h[i]))>=0 for i in range(len(new_h)))
    assert placement['total_curve_count']==21
    assert placement['strictly_less_than_archimedes_pi_12_lower'] is True
    return aa,new_h,new_pts


def verify(root:Path)->dict:
    root=Path(root)
    parent,old_h,old_shapes,old_sigs,original_pts,parent_sha=verify_parent(root)
    cert=json.loads((root/'certificates/CERTIFICATE_FBE_R04.json').read_text('utf-8'))
    assert cert['parent_fbe_r03_receipt_sha256']==parent['fbe_r03_receipt_sha256']
    placement=json.loads((root/'certificates/PLACEMENT_FBE_R04.json').read_text('utf-8'))
    verts,lens,turns,dirs,eps=verify_certificate(cert,old_h)
    area,new_h,new_pts=verify_placement(placement,cert,old_h,old_sigs,original_pts)
    return {'verdict':'PASS','parent_zip_sha256':parent_sha,'parent_curves':len(old_shapes),'new_chiral_curves':2,'total_curves':21,'all_o2_farkas_leaves':cert['leaf_count'],'max_dyadic_depth':cert['maximum_depth'],'robust_linf_eps_exact':qstr(eps),'robust_linf_eps_exceeds':'1/6000','old_area':qstr(polyarea(old_h)),'new_area_exact':qstr(area),'new_area_below_wetzel_sector_pi_12':'via Archimedes 223/71 < pi','new_hull_vertices':len(new_h),'guards':{'global_universality':False,'global_optimum':False,'shape_uniqueness':False}}


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
    print(json.dumps(verify(root),ensure_ascii=False,indent=2))
