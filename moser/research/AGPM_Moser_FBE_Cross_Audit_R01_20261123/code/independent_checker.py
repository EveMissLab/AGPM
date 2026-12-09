"""INDEPENDENT pure standard-library checker for AGPM × Moser FBE-R00 counterexample.

Zero dependency on produce code, SciPy, NumPy, GitHub FBE code, or trust in
numerical candidates. A successful verdict proves a specific EXACT unit-length
five-segment worm has NO SE(2) placement inside the pinned exact 11-vertex hull.
"""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'

def read_json(p):return json.loads(Path(p).read_bytes().decode('utf-8'))
def q(s):
    x=Q(s)
    if f'{x.numerator}/{x.denominator}' != s:raise ValueError('non-canonical fraction: '+s)
    return x

def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]

def quadratic_interval_min(a,b,c,lo,hi):
    vals=[a*lo*lo+b*lo+c,a*hi*hi+b*hi+c]
    if a>0:
        vertex=-b/(2*a)
        if lo<vertex<hi: vals.append(a*vertex*vertex+b*vertex+c)
    return min(vals)

def segment_directions(lengths,turns):
    ux,uy=Q(1),Q(0);returnvals=[]
    for k,l in enumerate(lengths):
        if l<=0:raise ValueError('nonpositive length')
        if ux*ux+uy*uy!=1:raise ValueError('direction not unit')
        returnvals.append((ux,uy))
        if k<len(turns):
            t=turns[k];d=1+t*t;c=(1-t*t)/d;s=(2*t)/d
            ux,uy=ux*c-uy*s,ux*s+uy*c
    return returnvals

def check(base=DATA):
    src=read_json(base/'fbe_r00_hull_52e6856.json')
    arc=read_json(base/'candidate_adversarial_unit_worm.json')
    proof=read_json(base/'all_se2_unsat_certificate.json')
    if proof.get('schema')!='agpm-moser-cross-audit-all-se2-unsat-v1': raise ValueError('wrong schema')
    if src.get('source_commit')!='52e685637cc859ca5f9f4efd7ba26aca8807b7d4': raise ValueError('wrong pinned source')
    if proof.get('source_commit')!=src['source_commit'] or arc['historical_source_commit']!=src['source_commit']:raise ValueError('wrong source linkage')
    P=[tuple(map(q,p)) for p in src['hull_vertices_exact']]
    V=[tuple(map(q,p)) for p in arc['vertices']]
    if len(P)!=11 or len(V)!=5:raise ValueError('wrong hull or curve size')
    # Full strict convexity check, not only local signs
    area2=sum(cross(P[i],P[(i+1)%len(P)]) for i in range(len(P)))
    if area2<=0 or area2/2!=q(src['hull_area_exact']):raise ValueError('area mismatch')
    for i in range(len(P)):
        e=sub(P[(i+1)%len(P)],P[i]);ne=sub(P[(i+2)%len(P)],P[(i+1)%len(P)])
        if cross(e,ne)<=0:raise ValueError('non-convex polygon')
        for k in range(len(P)):
            if cross(e,sub(P[k],P[i])) <0: raise ValueError('global convex hull violation')
    lengths=[q(l) for l in arc['segment_lengths']]; turns=[q(t) for t in arc['cayley_turns']]
    if len(lengths)!=4 or len(turns)!=3 or sum(lengths)!=1 or V[0]!=(0,0):raise ValueError('invalid exact length-one worm')
    U=segment_directions(lengths,turns)
    for j in range(4):
        if sub(V[j+1],V[j])!=(lengths[j]*U[j][0],lengths[j]*U[j][1]):raise ValueError('curve vertices inconsistent with exact Cayley construction')
    N=[]; B=[]
    for i in range(len(P)):
        v=sub(P[(i+1)%len(P)],P[i]);n=(v[1],-v[0]);N.append(n);B.append(dot(n,P[i]))
    all_leaves=proof['leaves']; seen=set();chart_sets={(mirror,chart):set() for mirror in (1,-1) for chart in (1,-1)};checks=0;minimum=None;minimum_eps=None
    for leaf in all_leaves:
        sign=leaf['chart'];mirror=leaf['mirror'];path=leaf['binary_path'];ids=leaf['facets'];verts=leaf['curve_vertices']
        if (mirror,sign) not in chart_sets or type(path)!=str or any(c not in '01' for c in path):raise ValueError('chart or path malformed')
        if path in chart_sets[(mirror,sign)]:raise ValueError('duplicate leaf')
        chart_sets[(mirror,sign)].add(path)
        if type(ids)!=list or len(ids)!=3 or len(set(ids))!=3 or not all(type(i)==int and 0<=i<len(P) for i in ids):raise ValueError('bad facet triple')
        if type(verts)!=list or len(verts)!=3 or not all(type(i)==int and 0<=i<len(V) for i in verts):raise ValueError('bad curve vertex indices')
        i,j,k=ids
        a,b,c=N[i],N[j],N[k]
        lambdas=[cross(b,c),cross(c,a),cross(a,b)]
        if all(w<0 for w in lambdas):lambdas=[-w for w in lambdas]
        if min(lambdas)<=0:raise ValueError('Farkas coefficients not all positive')
        if any(sum(lambdas[z]*N[idx][coord] for z,idx in enumerate(ids))!=0 for coord in (0,1)):raise ValueError('translation cancellation false')
        # Cayley t interval is exact dyadic partition of [-1,1].
        low,high=Q(-1),Q(1)
        for cbit in path:
            mid=(low+high)/2
            if cbit=='0':high=mid
            else:low=mid
        A0=B0=C0=Q(0)
        for idx,w,pidx in zip(ids,lambdas,verts):
            nx,ny=N[idx];vx,vy=V[pidx];vy=mirror*vy
            A0+=w*(nx*vx+ny*vy)
            B0+=w*(-nx*vy+ny*vx)
            C0+=w*B[idx]
        # epsilon*( A*cos + B*sin ) - C, theta = 2 atan(t) or pi+2 atan(t).
        aa=-sign*A0-C0;bb=2*sign*B0;cc=sign*A0-C0
        minnumer=quadratic_interval_min(aa,bb,cc,low,high)
        if minnumer<=0:raise ValueError(f'nonpositive all-real rotation certificate chart={sign}, path={path}')
        # Normalized margin scales out large facet coefficients and has a meaningful physical interpretation.
        norm=sum(lambdas)
        low_margin=minnumer/(2*norm)
        if minimum is None or low_margin<minimum:minimum=low_margin
        # Robustness: for any K' contained in Euclidean epsilon-offset K+epsilon B,
        # each support b_i increases by at most epsilon*|normal_i|_2,
        # conservatively <= epsilon*(|mx|+|my|).
        l1norm=sum(lambdas[z]*(abs(N[idx][0])+abs(N[idx][1])) for z,idx in enumerate(ids))
        eps_lb=minnumer/(2*l1norm)
        if minimum_eps is None or eps_lb<minimum_eps: minimum_eps=eps_lb
        checks+=1
    # Prefix code full-binary-tree cover. No roots missed, no overlaps, no gaps.
    for (mirror,sign),codes in chart_sets.items():
        def tree(prefix):
            if prefix in codes:
                if any(other!=prefix and other.startswith(prefix) for other in codes):raise ValueError('overlapping dyadic intervals')
                return 1
            if not any(k.startswith(prefix) for k in codes):raise ValueError('missing interval '+str(sign)+' '+prefix)
            return tree(prefix+'0')+tree(prefix+'1')
        count=tree('')
        if count !=len(codes):raise ValueError('unreachable leaf')
    if minimum_eps<=Q(1,3000):raise ValueError('robust full-O2 epsilon margin not above 1/3000')
    if checks!=proof['stats']['leaf_count'] or max(map(lambda x:len(x['binary_path']),all_leaves))!=proof['stats']['max_depth']:raise ValueError('statistics mismatch')
    return {'verdict':'CERTIFIED_ALL_O2_E2_UNSAT','source_commit':src['source_commit'],'curve_segments':len(lengths),'curve_total_arclength':'1/1','hull_area_exact':src['hull_area_exact'],'positive_dyadic_leaves':checks,'chart_counts':{f'mirror_{k[0]}_chart_{k[1]}':len(v) for k,v in chart_sets.items()},'maxdepth':proof['stats']['max_depth'],'smallest_normalized_margin_lb':f'{minimum.numerator}/{minimum.denominator}','smallest_normalized_margin_lb_approx':float(minimum),'robust_outer_Hausdorff_epsilon_lb_exact':f'{minimum_eps.numerator}/{minimum_eps.denominator}','robust_outer_Hausdorff_epsilon_lb_approx':float(minimum_eps),'simple_certified_epsilon':'1/3000'}

if __name__=='__main__':
    result=check()
    print(json.dumps(result,ensure_ascii=False,indent=2))
