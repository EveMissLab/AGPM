"""Independent W10 exact finite-net verifier (no W10 producer/core imports).

The W9 *origin receipt* is separately checked by the Windows integration gate.
This checker reconstructs the W9 polygon from W5/W6/W7/W8 steps, then verifies
all W10 exact rational angle/translation inequalities and the bounded catalog
next-step gap.  A catalog gap is not a proof of unplaceability in SE(2).
"""
from __future__ import annotations
from fractions import Fraction as Q
from dataclasses import dataclass
import hashlib,json,re

SCHEMA='agpm-moser-w10-cayley-subcell-reassignment-v1'
SCOPE='PINNED_W9_SE2_FINITE_NET_32_CAYLEY_SUBCELLS_UNIFORM_SUPPORT_EROSION'
BRIDGE='EXACT_RATIONAL_CAYLEY_INTERVAL_HALFPLANES_WITH_PATHWISE_TRANSLATIONS'
PARENT_SHA='2d85398cb90ecde912188fa1c7eaa079c1d74fd42a7f8a1601974f52e9db488f'
OLD_AREA=Q('830330978200443183710333/211541331529692799303680')
NOTE=('All 1089 W3 n=2 q=1/4 finite paths only; 32 rational Cayley subcells '
      'refine four preexisting SE2 cells; every path receives one fixed rational '
      'translation valid for all real angles in its selected subcell and L-infinity '
      'perturbations of radius 1/2. The first unplaceable path at the next '
      'uniform-support grid step is a fixed-catalog failure, not geometric '
      'impossibility. W3 analytic approximation bridge and Python arithmetic '
      'checker remain outside Lean. No Moser optimality or new competitive bound.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(ok,detail):
    if not ok:raise ValueError(detail)


def shape(x,keys):
    require(type(x) is dict and set(x)==set(keys),'bad field set')


def exact(s):
    require(type(s) is str and 1<=len(s)<=180,'bad rational string')
    q=Q(s)
    require(str(q)==s and q.numerator.bit_length()<=512 and q.denominator.bit_length()<=512,
            'noncanonical or oversized rational')
    return q


def sha(obj):
    data=json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n'
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def dot(a,b):return a[0]*b[0]+a[1]*b[1]


def intersect(n,a,m,b):
    det=n[0]*m[1]-n[1]*m[0]
    require(det!=0,'parallel facet lines')
    return ((a*m[1]-n[1]*b)/det,(n[0]*b-a*m[0])/det)


def polygon(normals,rhs):
    require(len(normals)==len(rhs)==8,'eight facets required')
    vertices=tuple(intersect(normals[(i-1)%8],rhs[(i-1)%8],normals[i],rhs[i]) for i in range(8))
    for i,n in enumerate(normals):
        require(dot(n,vertices[i])==rhs[i] and dot(n,vertices[(i+1)%8])==rhs[i]
                and all(dot(n,v)<=rhs[i] for v in vertices),'inactive/inverted support facet')
    for i in range(8):
        a,b,c=vertices[(i-1)%8],vertices[i],vertices[(i+1)%8]
        turn=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        require(turn>0,'non-strictly convex polygon')
    twice=sum((vertices[i][0]*vertices[(i+1)%8][1]-vertices[(i+1)%8][0]*vertices[i][1] for i in range(8)),Q(0))
    require(twice>0,'zero/nonpositive polygon area')
    return vertices,twice/2


def source_geometry():
    """Rebuild W9 baseline without calling or trusting the W10 producer."""
    w5=((-Q(9,8),-Q(29,32)),(Q(9,8),-Q(29,32)),(Q(37,32),-Q(7,8)),
        (Q(37,32),Q(7,8)),(Q(9,8),Q(29,32)),(-Q(9,8),Q(29,32)),
        (-Q(37,32),Q(7,8)),(-Q(37,32),-Q(7,8)))
    n0=((Q(0),-Q(1)),(Q(1),-Q(1)),(Q(1),Q(0)),(Q(1),Q(1)),
        (Q(0),Q(1)),(-Q(1),Q(1)),(-Q(1),Q(0)),(-Q(1),-Q(1)))
    w6=tuple((x*Q(994,1024),y*Q(994,1024)) for x,y in w5)
    offsets=(56,96,11,46,0,35,0,91)
    w7_rhs=tuple(dot(n0[i],w6[i])-Q(offsets[i],8192) for i in range(8))
    counts=(0,12,0,0,0,0,0,-1)
    n=tuple((nx-Q(k,32768)*ny,ny+Q(k,32768)*nx) for (nx,ny),k in zip(n0,counts))
    w9_rhs=tuple(b-Q(35,65536) for b in w7_rhs)
    old,area=polygon(n,w9_rhs)
    require(area==OLD_AREA,'pinned W9 exact polygon did not reconstruct')
    return n,w9_rhs,old


def angle_subcells():
    base=(Q(0),Q(1),-Q(3,4),Q(3,4));width=Q(1,2048);out=[]
    for centre in base:
        for j in range(8):
            inner_centre=centre-width+Q(2*j+1,8)*width
            subradius=width/8
            require(centre-width<=inner_centre-subradius and
                    inner_centre+subradius<=centre+width,'subcell escaped inherited angle range')
            out.append((inner_centre,subradius,1))
    require(len(out)==32,'catalog count changed')
    return tuple(out)


def grid_paths():
    paths=[((Q(0),Q(0)),)]
    for k in (1,2):
        gridstep=Q(1,4)
        outer=Q(k,2)+gridstep/2
        lim=int(outer//gridstep)
        nodes=tuple((Q(a,4),Q(b,4)) for a in range(-lim,lim+1) for b in range(-lim,lim+1))
        next_paths=[]
        for path in paths:
            for pt in nodes:
                if (abs(pt[0]-path[-1][0])<=Q(3,4) and
                    abs(pt[1]-path[-1][1])<=Q(3,4)):
                    next_paths.append(path+(pt,))
        paths=next_paths
    require(len(paths)==1089,'W3 dictionary cardinality changed')
    return tuple(paths)


def cosine_sine_outer(t,r):
    left=t-r;right=t+r
    sqlo=Q(0) if left<=0<=right else min(left*left,right*right)
    sqhi=max(left*left,right*right)
    dlo,dhi=1+sqlo,1+sqhi
    def frac_enclose(lo,hi):
        vals=(lo/dlo,lo/dhi,hi/dlo,hi/dhi)
        return min(vals),max(vals)
    return frac_enclose(1-sqhi,1-sqlo),frac_enclose(2*left,2*right)


def _mul_interval(q,a):
    x,y=a[0]*q,a[1]*q
    return min(x,y),max(x,y)


def _sum_interval(a,b):return a[0]+b[0],a[1]+b[1]


def projections(paths,cells,normals):
    vertices=tuple(sorted({point for path in paths for point in path}))
    lookup={p:i for i,p in enumerate(vertices)}
    basis=[]
    for t,r,hand in cells:
        require(hand==1,'E2 reflections forbidden in W10')
        c,s=cosine_sine_outer(t,r)
        basis.append(tuple(tuple(_sum_interval(_mul_interval(nx*x+ny*y,c),
                                                _mul_interval(ny*x-nx*y,s))[1]
                                 for nx,ny in normals) for x,y in vertices))
    erosion=tuple(Q(1,2)*(abs(nx)+abs(ny)) for nx,ny in normals)
    for path in paths:
        indexes=tuple(lookup[v] for v in path)
        yield tuple(tuple(max(basis[j][k][i] for k in indexes)+erosion[i]
                          for i in range(8)) for j in range(32))


def feasible_translation(normals,projections,rhs):
    b=tuple(x-y for x,y in zip(rhs,projections))
    if all(v>=0 for v in b):return Q(0),Q(0)
    if (normals[0]==(Q(0),-Q(1)) and normals[2]==(Q(1),Q(0)) and
        normals[4]==(Q(0),Q(1)) and normals[6]==(-Q(1),Q(0))):
        mid=((b[2]-b[6])/2,(b[4]-b[0])/2)
        if all(dot(n,mid)<=bi for n,bi in zip(normals,b)):return mid
    # A feasible intersection is bounded: four axis facets are present.
    # Every nonempty compact 2D polytope has a vertex at two active lines,
    # including degeneracies to a segment or singleton.
    for i in range(8):
        for j in range(i+1,8):
            a,c=normals[i],normals[j]
            d=a[0]*c[1]-a[1]*c[0]
            if not d:continue
            pt=((b[i]*c[1]-a[1]*b[j])/d,
                (a[0]*b[j]-b[i]*c[0])/d)
            if all(dot(n,pt)<=rhs_i for n,rhs_i in zip(normals,b)):
                return pt
    return None


def inspect(cert):
    shape(cert,{'schema','scope','bridge','source','source_sha256',
        'parent_w9_replay_sha256','inherited_angular_cells','refined_angular_cells',
        'angle_subcell_catalog_exhausted','baseline_polygon','new_polygon',
        'facet_normals_exact','new_facet_support_rhs_exact','old_area_exact',
        'new_area_exact','area_reduction_exact','area_reduction_fraction_exact',
        'dictionary_total_paths','examined_paths','dictionary_exhausted',
        'placements','subcell_usage_counts','global_min_slack_exact',
        'next_erosion_probe','outcome','orientation_group',
        'fixed_catalog_uniform_grid_threshold_only',
        'global_moser_optimum_proved','competitive_new_moser_bound_proved',
        'all_rotation_angles_exhausted','lean_machine_checked','note'})
    require((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),
            'proof type was changed')
    source=cert['source']
    shape(source,{'id','parent_w9_replay_sha256','angle_subdivision_factor',
                  'uniform_support_erosion_denominator','uniform_support_erosion_steps',
                  'max_paths','probe_next_grid_step','search_policy'})
    require(type(source['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',source['id']) is not None,'invalid source id')
    require(source['parent_w9_replay_sha256']==PARENT_SHA and
            cert['parent_w9_replay_sha256']==PARENT_SHA and cert['source_sha256']==sha(source),
            'W9 provenance or source digest changed')
    require(type(source['angle_subdivision_factor']) is int and source['angle_subdivision_factor']==8
            and type(source['uniform_support_erosion_denominator']) is int and
            source['uniform_support_erosion_denominator']==65536 and
            type(source['uniform_support_erosion_steps']) is int and
            source['uniform_support_erosion_steps']==57 and
            type(source['max_paths']) is int and 1<=source['max_paths']<=1089 and
            type(source['probe_next_grid_step']) is bool and
            source['probe_next_grid_step']==(source['max_paths']==1089) and
            source['search_policy']=='EXACT_EIGHT_WAY_CAYLEY_REFINEMENT_FIRST_FEASIBLE_RATIONAL_TRANSLATION',
            'unapproved search policy or finite budget')
    n,old_rhs,old=source_geometry()
    erosion=Q(source['uniform_support_erosion_steps'],65536)
    h=tuple(b-erosion for b in old_rhs)
    pts,area=polygon(n,h)
    require(area<OLD_AREA,'strict area descent absent')
    def xy(value):
        require(type(value) is list and len(value)==2,'malformed exact point')
        return tuple(exact(v) for v in value)
    require(cert['baseline_polygon']==[[str(x),str(y)] for x,y in old]
            and cert['new_polygon']==[[str(x),str(y)] for x,y in pts],
            'polygon geometry mismatched')
    require(cert['facet_normals_exact']==[[str(x),str(y)] for x,y in n]
            and cert['new_facet_support_rhs_exact']==[str(x) for x in h],
            'facet directions/supports changed')
    require(cert['old_area_exact']==str(OLD_AREA) and
            cert['new_area_exact']==str(area) and
            cert['area_reduction_exact']==str(OLD_AREA-area) and
            cert['area_reduction_fraction_exact']==str((OLD_AREA-area)/OLD_AREA),
            'area proof not independently reproducible')
    bases=[(Q(0),Q(1,2048),1),(Q(1),Q(1,2048),1),(-Q(3,4),Q(1,2048),1),(Q(3,4),Q(1,2048),1)]
    cells=angle_subcells()
    require(cert['inherited_angular_cells']==[[str(t),str(r),hand] for t,r,hand in bases]
            and cert['refined_angular_cells']==[[str(t),str(r),hand] for t,r,hand in cells]
            and cert['angle_subcell_catalog_exhausted'] is True,
            'refined Cayley catalog changed or incomplete')
    paths=grid_paths()
    budget=source['max_paths']
    require(cert['dictionary_total_paths']==1089 and
            type(cert['examined_paths']) is int and cert['examined_paths']==budget and
            cert['dictionary_exhausted'] is (budget==1089) and
            type(cert['placements']) is list and len(cert['placements'])==budget,
            'finite dictionary and budget gate invalid')
    usages=[0]*32;lowest=None;first_gap=None
    projections_all=projections(paths,cells,n)
    # Full dictionary is reconstructed independently; probe at the immediately
    # next support-grid step only for the fully exhausted current profile.
    for i,upper_set in enumerate(projections_all):
        if i<budget:
            row=cert['placements'][i]
            shape(row,{'path_index','angle_subcell_index','translation','min_certified_slack_exact'})
            require(type(row['path_index']) is int and row['path_index']==i,'missing/out-of-order path')
            angle_idx=row['angle_subcell_index']
            require(type(angle_idx) is int and 0<=angle_idx<32,'invalid angle subcell ID')
            choice=None
            for j,limits in enumerate(upper_set):
                t=feasible_translation(n,limits,h)
                if t is not None:
                    choice=(j,t,limits)
                    break
            require(choice is not None and angle_idx==choice[0],
                    'pathwise angle reassignment invalid or not canonical')
            tr=xy(row['translation'])
            require(tr==choice[1],'pathwise translation was changed')
            margins=tuple(h[k]-choice[2][k]-dot(n[k],tr) for k in range(8))
            require(all(m>=0 for m in margins),'some angle in chosen cell is not certified')
            slack=min(margins)
            require(row['min_certified_slack_exact']==str(slack),'pathwise support slack forged')
            lowest=slack if lowest is None else min(lowest,slack)
            usages[angle_idx]+=1
        if budget==1089 and first_gap is None:
            next_h=tuple(x-Q(1,65536) for x in h)
            if all(feasible_translation(n,limits,next_h) is None for limits in upper_set):
                first_gap=i
    require(cert['subcell_usage_counts']==usages and sum(usages)==budget
            and cert['global_min_slack_exact']==str(lowest),
            'global path/angle/slack ledger malformed')
    if budget==1089:
        require(first_gap is not None,'claimed next-step grid gate not found')
        require(cert['next_erosion_probe']=={
            'inward_steps':58,'first_catalog_gap_path_index':first_gap,
            'angle_subcells_examined':32,'meaning':'FINITE_32_SUBCELL_CATALOG_INSUFFICIENT_NOT_SE2_IMPOSSIBILITY'},
            'next-step gap not independently reproduced')
        expected='CERTIFIED_REFINED_SE2_FINITE_NET_GRID_THRESHOLD'
    else:
        require(cert['next_erosion_probe'] is None,'prefix budget cannot claim next-step failure')
        expected='CERTIFIED_BUDGETED_REFINED_SE2_PREFIX'
    require(cert['outcome']==expected and cert['orientation_group']=='SE2' and
            cert['fixed_catalog_uniform_grid_threshold_only'] is True and
            all(cert[k] is False for k in ('global_moser_optimum_proved',
                'competitive_new_moser_bound_proved','all_rotation_angles_exhausted',
                'lean_machine_checked')) and cert['note']==NOTE,
            'certificate overclaims theorem or changes fixed scope')
    return expected,budget,area,first_gap


def verify(cert):
    try:
        expected,budget,area,gap=inspect(cert)
        return Verification(True,'ACCEPTED_'+expected,
                            f'{budget}/1089 exact pathwise SE2 subcells, 32-cell catalog; '
                            f'area {area}; next-grid first gap {gap}; no Moser optimum')
    except (ValueError,KeyError,TypeError,IndexError,OverflowError,
            ZeroDivisionError,RecursionError,AssertionError) as e:
        return Verification(False,'REJECTED',str(e)[:260])
