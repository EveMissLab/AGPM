"""Independent W3 bounded grid-cover verifier.

No import of W3 source/producer modules. Reconstructs full lattice and checks
AGPM-M1 witness proofs separately. The analytic rounding/chord lemma is stated
and proved in the formal Markdown source, not mechanically proved by Python.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .m1_formula import Affine,AllOf,encode,exact
from .m1_checker import verify_certificate
from . import moser_w1_checker as base
import json,hashlib,re

SCHEMA='agpm-moser-w3-finite-net-v1'
SCOPE='BOUNDED_FINITE_LATTICE_NET_WITH_OPTIONAL_COARSE_GLOBAL_INCLUSION'
BRIDGE='ARCLENGTH_LIPSCHITZ_ROUNDING_CHORD_ERROR_PLUS_CONVEX_LINF_MARGIN'
CURVE_CLASS='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ'
PLACEMENT='IDENTITY_IN_SE2_TRANSLATION_OF_START_TO_ORIGIN'
TUBE_METRIC='EUCLIDEAN_SUP_BOUNDED_BY_LINF_HALFSPACE_MARGIN'
LIMIT=20000

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def need(predicate,msg):
    if not predicate:raise ValueError(msg)


def fields(obj,names):
    need(type(obj) is dict and set(obj)==set(names),'incorrect certificate/source field set')


def sha(obj):
    payload=(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def dictionary(n,q):
    """Separate bounded enumeration of all admissible rounded vertex chains."""
    paths=[((F(0),F(0)),)]
    for i in range(1,n+1):
        limit=F(i,n)+q/F(2)
        max_k=limit//q
        stage=[]
        for prefix in paths:
            x0,y0=prefix[-1]
            for a in range(-max_k,max_k+1):
                x=q*a
                if abs(x-x0)>F(1,n)+q:continue
                for b in range(-max_k,max_k+1):
                    y=q*b
                    if abs(y-y0)<=F(1,n)+q:
                        stage.append(prefix+((x,y),))
                        need(len(stage)<=LIMIT,'dictionary exceeded approved resource bound')
        paths=stage
    return tuple(paths)


def marshal(paths):
    return [[ [str(x),str(y)] for x,y in trajectory] for trajectory in paths]


def clearance(vertices,p):
    vals=[]
    for j,(x,y) in enumerate(vertices):
        u,v=vertices[(j+1)%len(vertices)]
        dx=u-x;dy=v-y
        vals.append((dx*(p[1]-y)-dy*(p[0]-x))/(abs(dx)+abs(dy)))
    return min(vals)


def expected_formula(poly,r):
    f=None
    for j,(x,y) in enumerate(poly):
        u,v=poly[(j+1)%len(poly)];dx=u-x;dy=v-y
        atom=Affine((dy,-dx),dx*y-dy*x+r*(abs(dx)+abs(dy)),'le')
        f=atom if f is None else AllOf(f,atom)
    return encode(f)


def verify(cert):
    try:
        fields(cert,{'schema','scope','bridge','source','source_sha256','dictionary','container_area_exact',
                     'accepted_vertices','insufficient_margin_vertices','accepted_m1_count','insufficient_margin_count',
                     'outcome','all_curve_parameters_covered','all_placements_in_SE2','reflection_used',
                     'geometry_optimality_proved','competitive_moser_upper_bound_proved',
                     'counterexample_to_moser','machine_formally_proved','note'})
        need(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['bridge']==BRIDGE,
             'unsupported certificate grammar/claim scope')
        source=cert['source']
        fields(source,{'id','container_polygon','mesh_intervals','grid_step','path_budget','curve_class','placement','tube_metric'})
        need(type(source['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',source['id']) is not None,'invalid id')
        n=source['mesh_intervals'];budget=source['path_budget']
        need(type(n) is int and 1<=n<=3 and type(budget) is int and 1<=budget<=LIMIT,'unsupported grid/budget')
        q=base.num(source['grid_step'])
        need(q.numerator==1 and 2<=q.denominator<=8,'unsupported rational grid step')
        need(source['curve_class']==CURVE_CLASS and source['placement']==PLACEMENT and source['tube_metric']==TUBE_METRIC,
             'source altered the theorem/placement/error semantics')
        need(cert['source_sha256']==sha(source),'source fingerprint mismatch')
        poly,area=base.convex_polygon(source['container_polygon'])
        need(cert['container_area_exact']==str(area),'polygon area mismatch')
        paths=dictionary(n,q)
        count=len(paths);processed=min(budget,count)
        r=F(1,2*n)+q
        net=cert['dictionary']
        fields(net,{'mesh_intervals','grid_step','epsilon','total_paths','processed_paths',
                    'all_paths_sha256','processed_prefix_sha256','unique_processed_vertices',
                    'exhausted','overapproximation_not_all_length_one_paths'})
        need(type(net['mesh_intervals']) is int and net['mesh_intervals']==n and
             net['grid_step']==str(q) and net['epsilon']==str(r),'mesh radius/parameters mismatch')
        need(type(net['total_paths']) is int and net['total_paths']==count and
             type(net['processed_paths']) is int and net['processed_paths']==processed,
             'incorrect finite dictionary count')
        need(net['all_paths_sha256']==sha(marshal(paths)) and
             net['processed_prefix_sha256']==sha(marshal(paths[:processed])),
             'finite dictionary digest/prefix mismatch')
        seen=tuple(sorted({p for path in paths[:processed] for p in path}))
        need(type(net['unique_processed_vertices']) is int and net['unique_processed_vertices']==len(seen),
             'wrong unique grid vertices')
        exhausted=processed==count
        need(net['exhausted'] is exhausted and net['overapproximation_not_all_length_one_paths'] is True,
             'exhaustion/overapproximation mislabelled')
        yes=[(p,clearance(poly,p)) for p in seen if clearance(poly,p)>=r]
        no=[(p,clearance(poly,p)) for p in seen if clearance(poly,p)<r]
        need(type(cert['accepted_vertices']) is list and len(cert['accepted_vertices'])==len(yes),
             'missing or extra accepted grid vertices')
        need(type(cert['insufficient_margin_vertices']) is list and len(cert['insufficient_margin_vertices'])==len(no),
             'missing or extra insufficient margin vertices')
        formula=expected_formula(poly,r)
        for rec,(p,actual) in zip(cert['accepted_vertices'],yes):
            fields(rec,{'point','linf_clearance','m1_witness'})
            x,y=p
            need(rec['point']==[str(x),str(y)] and rec['linf_clearance']==str(actual),
                 'accepted vertex/clearance mismatch')
            proof=rec['m1_witness']
            need(type(proof) is dict and proof.get('formula')==formula and
                 proof.get('claim')=='WITNESS_PROVED' and proof.get('witness')==[str(x),str(y)] and
                 proof.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                   [str(y-F(1,4)),str(y+F(1,4))]],
                 'M1 source vertex, cell or contracted polygon forged')
            res=verify_certificate(proof)
            need(res.accepted and res.verdict=='ACCEPTED_WITNESS_PROVED',
                 'independent AGPM M1 checker rejected witness')
        for rec,(p,actual) in zip(cert['insufficient_margin_vertices'],no):
            fields(rec,{'point','linf_clearance'})
            need(rec['point']==[str(p[0]),str(p[1])] and rec['linf_clearance']==str(actual),
                 'insufficient-margin vertex was altered')
        need(type(cert['accepted_m1_count']) is int and cert['accepted_m1_count']==len(yes) and
             type(cert['insufficient_margin_count']) is int and cert['insufficient_margin_count']==len(no),
             'M1/grid audit counts incorrect')
        covers=exhausted and not no
        status=('NOT_EXHAUSTED' if not exhausted else
                'INSUFFICIENT_IDENTITY_PLACEMENT' if no else
                'COARSE_NORMALIZED_CLASS_COVER_CERTIFIED')
        need(cert['outcome']==status and cert['all_curve_parameters_covered'] is covers,
             'invalid claim promotion: budget/exhaustion/margins')
        need(cert['all_placements_in_SE2'] is True and cert['reflection_used'] is False,
             'orientation/existence claim incorrectly labelled')
        for guard in ('geometry_optimality_proved','competitive_moser_upper_bound_proved',
                      'counterexample_to_moser','machine_formally_proved'):
            need(cert[guard] is False,'forbidden unsupported claim '+guard)
        need(cert['note']=='One normalized arclength parametrization per unit-length curve; fixed identity placement only. Exhaustive toy square is a noncompetitive universal upper bound, not an optimum.',
             'claim caveat altered')
        return Verification(True,'ACCEPTED_'+status,
            f'exact net {processed}/{count} paths, {len(yes)} contracted M1 witnesses, '
            f'{len(no)} missing identity margins, epsilon={r}; global optimality NOT proved')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError) as e:
        return Verification(False,'REJECTED',str(e)[:250])
