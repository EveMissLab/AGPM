"""Independent rational cross-audit of uploaded Gemini reply.

Stdlib-only; no imports from Gemini verifier, GPT verifier, or AGPM modules.
Accepts parent ZIP as an immutable data source. No floating-point mathematical verdicts.
"""
from __future__ import annotations
import json, zipfile, hashlib, math, itertools, sys
from fractions import Fraction as Q
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PARENT = ROOT/'parents'/'AGPM_Moser_FBE_Cross_Audit_Gemini_Reply_R01_20261123.zip'
PREFIX='AGPM_Moser_FBE_Cross_Audit_Gemini_Reply_R01_20261123/'

def pair(z): return (Q(z[0]),Q(z[1]))
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def cross(a,b): return a[0]*b[1]-a[1]*b[0]
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def shoelace(h): return sum((cross(h[i],h[(i+1)%len(h)]) for i in range(len(h))),Q(0))/2

def hull(pts):
    ps=sorted(set(pts))
    if len(ps)<3: raise AssertionError('degenerate hull')
    lo=[]; hi=[]
    for p in ps:
        while len(lo)>1 and cross(sub(lo[-1],lo[-2]),sub(p,lo[-1])) <= 0:lo.pop()
        lo.append(p)
    for p in reversed(ps):
        while len(hi)>1 and cross(sub(hi[-1],hi[-2]),sub(p,hi[-1])) <= 0:hi.pop()
        hi.append(p)
    return lo[:-1]+hi[:-1]

def midpoint(a,b):return (a+b)/2

def dyadic(path):
    a,b=Q(-1),Q(1)
    for c in path:
        m=midpoint(a,b)
        if c=='0':b=m
        elif c=='1':a=m
        else:raise AssertionError('bad dyadic path')
    return a,b

def check_O2(h,curve,leaves):
    assert h==hull(h),'hull must be strict convex CCW'
    facets=[]
    for i,p in enumerate(h):
        e=sub(h[(i+1)%len(h)],p)
        n=(e[1],-e[0]); b=dot(n,p)
        assert all(dot(n,q) <= b for q in h)
        facets.append((n,b))
    charts={}
    eps=None
    for lf in leaves:
        mirror,half=int(lf['mirror']),int(lf['chart']); assert mirror in (-1,1) and half in (-1,1)
        a,b=dyadic(lf['binary_path'])
        charts.setdefault((mirror,half),[]).append((a,b))
        f=lf['facets']; v=lf['curve_vertices'];assert len(f)==len(v)==3
        (n0,b0),(n1,b1),(n2,b2)=[facets[i] for i in f]
        det=cross(n0,n1);assert det!=0
        # Exact balance lambda0*n0+lambda1*n1+n2=0.
        l0=-cross(n2,n1)/det
        l1=-cross(n0,n2)/det
        assert min(l0,l1)>0 and l0*n0[0]+l1*n1[0]+n2[0]==0 and l0*n0[1]+l1*n1[1]+n2[1]==0
        C=[Q(0),Q(0),Q(0)]
        for lam,(n,rhs),index in zip((l0,l1,Q(1)),[(n0,b0),(n1,b1),(n2,b2)],v):
            x,y=curve[index];y*=mirror
            C[0]+=lam*(half*dot(n,(x,y))-rhs)
            C[1]+=lam*(half*2*(n[1]*x-n[0]*y))
            C[2]+=lam*(-half*dot(n,(x,y))-rhs)
        vals=[C[0]+a*C[1]+a*a*C[2],C[0]+b*C[1]+b*b*C[2]]
        if C[2]>0:
            opt=-C[1]/(2*C[2])
            if a<=opt<=b:vals.append(C[0]+C[1]*opt+C[2]*opt*opt)
        m=min(vals);assert m>0
        denom=2*sum((lam*(abs(n[0])+abs(n[1])) for lam,n in ((l0,n0),(l1,n1),(Q(1),n2))),Q(0))
        e=m/denom
        if eps is None or e<eps:eps=e
    assert set(charts)==set(itertools.product((-1,1),repeat=2))
    for k,iv in charts.items():
        iv.sort(); assert iv[0][0]==-1 and iv[-1][1]==1
        assert all(iv[i][1]==iv[i+1][0] for i in range(len(iv)-1))
    assert eps>Q(1,3000)
    return {'leaves':len(leaves),'chart_counts':{str(k):len(v) for k,v in charts.items()},'robust_eps':str(eps)}

def cayley(t):
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    assert c*c+s*s==1
    return c,s

def rotate(v,t):
    c,s=cayley(t);return(c*v[0]-s*v[1],s*v[0]+c*v[1])

def original_worm():
    p=(Q(0),Q(0));out=[p];u=(Q(1),Q(0))
    for i,ell in enumerate([Q(9,20),Q(1,6),Q(1,24),Q(41,120)]):
        p=(p[0]+ell*u[0],p[1]+ell*u[1]);out.append(p)
        if i<3: u=rotate(u,[Q(1),Q(1,4),Q(1,8)][i])
    return out

def exact_length_and_signature(points):
    edges=[sub(b,a) for a,b in zip(points,points[1:])]
    lengths=[]
    for e in edges:
        sq=dot(e,e); assert sq>0
        n=math.isqrt(sq.numerator);d=math.isqrt(sq.denominator)
        assert n*n==sq.numerator and d*d==sq.denominator,'nonrational edge length'
        lengths.append(Q(n,d))
    assert sum(lengths,Q(0))==1,'worm not exact unit length'
    return tuple(lengths),tuple((dot(a,b),cross(a,b)) for a,b in zip(edges,edges[1:]))

def canonical_signature(points):
    sig=exact_length_and_signature(points)
    l,dc=sig
    rev=(tuple(reversed(l)),tuple((d,-c) for d,c in reversed(dc)))
    return min(sig,rev)

def solve_system(A,b):
    n=len(b);m=[list(A[i])+[b[i]] for i in range(n)]
    for k in range(n):
        piv=next((i for i in range(k,n) if m[i][k]!=0),None)
        if piv is None:return None
        m[k],m[piv]=m[piv],m[k]
        div=m[k][k]; m[k]=[x/div for x in m[k]]
        for i in range(n):
            if i==k:continue
            a=m[i][k]
            if a:m[i]=[x-a*y for x,y in zip(m[i],m[k])]
    return [m[i][-1] for i in range(n)]

def kkt_pillar(h,points):
    n=len(h);cols=[];details=[]
    for vi,p in enumerate(points):
        for fi in range(n):
            e=sub(h[(fi+1)%n],h[fi]);norm=(e[1],-e[0]);rhs=dot(norm,h[fi])
            if dot(norm,p)==rhs:
                cols.append((norm[0],norm[1],cross(p,norm)))
                details.append((vi,fi))
    for idx in itertools.combinations(range(len(cols)),4):
        A=[[cols[j][row] for j in idx] for row in range(3)]+[[Q(1)]*4]
        w=solve_system(A,[Q(0),Q(0),Q(0),Q(1)])
        if w and all(q>=0 for q in w):
            assert sum(w)==1
            assert all(sum((w[k]*cols[j][r] for k,j in enumerate(idx)),Q(0))==0 for r in range(3))
            return {'contacts':[details[j] for j in idx],'weights':[str(x) for x in w]}
    raise AssertionError('no rational 4-contact KKT static equilibrium witness')

def run():
    with zipfile.ZipFile(PARENT) as z:
        assert z.testzip() is None
        manifest=z.read(PREFIX+'MANIFEST.sha256').decode('utf-8').splitlines()
        for line in manifest:
            want,name=line.split('  ',1)
            assert hashlib.sha256(z.read(PREFIX+name)).hexdigest()==want
        rec=json.loads(z.read(PREFIX+'CERTIFICATE_RECHECK.json'))
        new=json.loads(z.read(PREFIX+'FBE_R02_NEW_CANDIDATE.json'))
    w=original_worm();assert w==[pair(p) for p in rec['cross_audit_worm_vertices_exact']]
    old=[]
    for key in ('fbe_r00_ksnap_verification','fbe_r01_kfbe_verification'):
        d=rec[key];h=[pair(v) for v in d['hull_vertices_exact']]
        r=check_O2(h,w,d['leaves']);assert r['leaves']==d['leaf_count'];assert r['robust_eps']==d['global_l1_robust_eps_exact']
        old.append({'target':key,'area_exact':str(shoelace(h)),**r})
    placements=new['placements_17']; assert len(placements)==17
    h=[pair(p) for p in new['hull_vertices_exact']]
    allps=[pair(pt) for item in placements for pt in item['placed_vertices']]
    assert h==hull(allps) and len(h)==12
    A=shoelace(h); assert A==Q(new['hull_area_exact'])
    assert Q(219,1000)<A<Q(223,71*12)<Q(11,42)
    sigs={}
    for item in placements:
        pts=[pair(p) for p in item['placed_vertices']]
        sigs[item['curve_id']]=canonical_signature(pts)
    assert len(sigs)==17
    assert len(set(sigs.values()))==17,'duplicate curves under SE2/reversed traversal'
    for name,mirror in [('CrossAudit4_9_20',1),('CrossAudit4_9_20_Mirror',-1)]:
        pl=next(item for item in placements if item['curve_id']==name)
        t=Q(pl['cayley_t']); tx,ty=pair(pl['translation'])
        got=[pair(v) for v in pl['placed_vertices']]
        expected=[]
        for x,y in w:
            a,b=rotate((x,mirror*y),t)
            expected.append((a+tx,b+ty))
        assert got==expected, 'not faithful Cayley O2 placement of original worm'
    ps={it['curve_id']:[pair(v) for v in it['placed_vertices']] for it in placements}
    pillars={name:kkt_pillar(h,ps[name]) for name in new['exact_kkt_pillars']}
    assert len(pillars)==3
    for i,claim in enumerate(new['hull_vertex_owners']):
        assert i==claim['hull_vertex_idx'] and h[i]==pair(claim['vertex'])
        for owner in claim['owners']:
            assert ps[owner['curve_id']][owner['vertex_idx']]==h[i]
    guard=new['guards']
    for k in ['all_W1_universality_of_K_fbe2_proved','exact_moser_convex_constant_alpha_c_solved','equality_shape_rigidity_unique_moser_cover_proved','lean_coq_checked']:
        assert guard[k] is False
    return {'status':'PASS','parent_sha256':hashlib.sha256(PARENT.read_bytes()).hexdigest(),
            'old_all_O2_proofs':old,'candidate_area_exact':str(A),'candidate_hull_vertices':len(h),
            'exact_unit_worms':len(placements),'pairwise_se2_noncongruent_pairs':17*16//2,
            'enantiomer_faithful_exact_O2_placements':2,'exact_kkt_witnesses':pillars,
            'open_guards_verified':True,'stress_120_trial_is_numerical_only':True}

if __name__=='__main__':
    report=run()
    out=ROOT/'results'/'independent_verdict.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('PASS: two O2 UNSAT proofs, 17 unit-length pairwise noncongruent worms, exact area, 3 rational KKT witnesses')
