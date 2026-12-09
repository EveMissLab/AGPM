"""W2 small rule checker. Does not import W2 producer or W2 core.

Rechecks exact W1 input with its existing independent checker; then recomputes
W2 halfspaces, vertex positions, radii and M1 acceptance from first principles.
Passing means a bounded family tube, not the full Moser conjecture.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .m1_formula import Affine,AllOf,encode
from .m1_checker import verify_certificate
from . import moser_w1_checker as w1
import hashlib
import json

SCHEMA='agpm-moser-w2-robust-tube-v1'
SCOPE='ALL_DECLARED_AFFINE_FAMILIES_AND_EUCLIDEAN_SUP_NORM_TUBES_ONLY'
BRIDGE='EXACT_HALFSPACE_LINF_CLEARANCE_PLUS_ISOMETRIC_EUCLIDEAN_TUBE'
CLAIM='ROBUST_TUBES_OVER_DECLARED_FAMILIES_CERTIFIED'

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def _fields(obj, expected):
    if type(obj) is not dict or set(obj)!=set(expected):
        raise ValueError('unexpected/missing W2 fields')


def _need(condition,message):
    if not condition:raise ValueError(message)


def _margin_formula(vertices,radius):
    atoms=[]
    for i,(x,y) in enumerate(vertices):
        nx,ny=vertices[(i+1)%len(vertices)]
        dx,dy=nx-x,ny-y
        atoms.append(Affine((dy,-dx),dx*y-dy*x+radius*(abs(dx)+abs(dy)),'le'))
    form=atoms[0]
    for a in atoms[1:]:form=AllOf(form,a)
    return encode(form)


def _vertex_clearance(poly,p):
    minima=[]
    for i,a in enumerate(poly):
        b=poly[(i+1)%len(poly)]
        dx,dy=b[0]-a[0],b[1]-a[1]
        numerator=dx*(p[1]-a[1])-dy*(p[0]-a[0])
        minima.append(numerator/(abs(dx)+abs(dy)))
    return min(minima)


def verify(cert):
    try:
        _fields(cert,{'schema','scope','bridge','source','source_sha256','w1_certificate',
                      'container_area_exact','family_count','cell_count','m1_margin_witness_count',
                      'orientation_reversing_cell_count','positive_radius_cell_count','all_placements_in_SE2',
                      'families','mesh_lemma','claim','forall_declared_parameters',
                      'forall_paths_in_declared_uniform_tubes','all_unit_length_curves_covered',
                      'complete_finite_net_certified','global_moser_proved','external_bound_improved',
                      'lean_machine_checked'})
        _need(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['bridge']==BRIDGE and
              cert['claim']==CLAIM,'incorrect W2 scope/bridge/claim')
        _need(cert['forall_declared_parameters'] is True and cert['forall_paths_in_declared_uniform_tubes'] is True,
              'required bounded quantifier declarations missing')
        for forbidden in ['all_unit_length_curves_covered','complete_finite_net_certified',
                          'global_moser_proved','external_bound_improved','lean_machine_checked']:
            _need(cert[forbidden] is False,'forbidden universal/formal claim: '+forbidden)
        source=cert['source']
        _fields(source,{'w1_source','container_polygon','family_tubes','approximation_plan'})
        canonical=(json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
        _need(cert['source_sha256']==hashlib.sha256(canonical).hexdigest(),'source hash mismatch')
        w1cert=cert['w1_certificate']
        _need(type(w1cert) is dict and w1cert.get('source')==source['w1_source'],
              'W1 source bridge mismatch')
        previous=w1.verify(w1cert)
        _need(previous.accepted and previous.verdict=='ACCEPTED_CONTINUUM_AFFINE_FAMILIES',
              'independent upstream W1 checker rejected nested source')
        outer,area=w1.convex_polygon(source['container_polygon'])
        _need(cert['container_area_exact']==str(area),'incorrect outer polygon area')
        original=source['w1_source']
        _fields(original,{'polygon','families'})
        raw_families=original['families']
        tubes=source['family_tubes']
        reports=cert['families']
        _need(type(raw_families) is list and 1<=len(raw_families)<=16 and
              type(tubes) is list and len(tubes)==len(raw_families) and
              type(reports) is list and len(reports)==len(raw_families),'family census mismatch')
        _need(type(cert['family_count']) is int and cert['family_count']==len(raw_families),
              'incorrect family count')
        count_cells=count_m1=orientation_reversing=positive_radii=0
        for raw,tube,report in zip(raw_families,tubes,reports):
            name,base,links,cells=w1.family(raw)
            _fields(tube,{'id','cell_radii'})
            _fields(report,{'id','cells'})
            _need(tube['id']==report['id']==name,'family ID/order mismatch')
            radii=tube['cell_radii']
            outs=report['cells']
            _need(type(radii) is list and len(radii)==len(cells) and
                  type(outs) is list and len(outs)==len(cells),'radius/cell count mismatch')
            for ((a,b),motion),raw_radius,record in zip(cells,radii,outs):
                r=w1.num(raw_radius)
                _need(F(0)<=r<=1,'radius outside [0,1]')
                if motion[2]==-1:orientation_reversing+=1
                if r>0:positive_radii+=1
                _fields(record,{'interval','radius','endpoints'})
                _need(record['interval']==[str(a),str(b)] and record['radius']==str(r),
                      'parameter cell/radius mismatch')
                endpoints=record['endpoints']
                _need(type(endpoints) is list and len(endpoints)==2,'missing closed-cell endpoint')
                expected_formula=_margin_formula(outer,r)
                for t,endpoint in zip((a,b),endpoints):
                    _fields(endpoint,{'parameter','vertices','minimum_linf_clearance','m1_margin_witnesses'})
                    v=w1.vertices(base,links,motion,t)
                    _need(endpoint['parameter']==str(t) and
                          endpoint['vertices']==[[str(x),str(y)] for x,y in v],
                          'mismatched affine endpoint geometry')
                    clear=min(_vertex_clearance(outer,p) for p in v)
                    _need(endpoint['minimum_linf_clearance']==str(clear),
                          'forged endpoint clearance')
                    _need(clear>=r,'margin cannot enclose the declared radius')
                    m1=endpoint['m1_margin_witnesses']
                    _need(type(m1) is list and len(m1)==len(v),'missing M1 margin witnesses')
                    for (x,y),proof in zip(v,m1):
                        _need(type(proof) is dict and proof.get('formula')==expected_formula,
                              'M1 proof is not for the contracted polygon')
                        _need(proof.get('claim')=='WITNESS_PROVED' and proof.get('witness')==[str(x),str(y)],
                              'M1 point witness mismatch')
                        _need(proof.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                                  [str(y-F(1,4)),str(y+F(1,4))]],
                              'M1 witness host cell mismatch')
                        verdict=verify_certificate(proof)
                        _need(verdict.accepted and verdict.verdict=='ACCEPTED_WITNESS_PROVED',
                              'AGPM-M1 rejected contracted polygon witness')
                        count_m1+=1
                count_cells+=1
        _need(type(cert['cell_count']) is int and cert['cell_count']==count_cells,'cell count mismatch')
        _need(type(cert['m1_margin_witness_count']) is int and cert['m1_margin_witness_count']==count_m1,
              'M1 witness total mismatch')
        _need(type(cert['orientation_reversing_cell_count']) is int and
              cert['orientation_reversing_cell_count']==orientation_reversing,'orientation count mismatch')
        _need(type(cert['positive_radius_cell_count']) is int and
              cert['positive_radius_cell_count']==positive_radii,'positive radius count mismatch')
        _need(cert['all_placements_in_SE2'] is (orientation_reversing==0),
              'SE(2) claim conflicts with declared handedness')
        plan=source['approximation_plan']
        _fields(plan,{'mesh_intervals','grid_step','normalized_start','dictionary_complete'})
        n=plan['mesh_intervals']
        _need(type(n) is int and 1<=n<=4096,'invalid mesh count')
        q=w1.num(plan['grid_step'])
        _need(q>0 and q<=1 and q.numerator==1 and q.denominator<=4096,
              'invalid exact snapped grid')
        _need(plan['normalized_start']==['0','0'] and plan['dictionary_complete'] is False,
              'unproved completeness of finite dictionary')
        mesh=cert['mesh_lemma']
        _fields(mesh,{'mesh_intervals','grid_step','euclidean_uniform_error_upper',
                      'quantization_grid_points_per_axis','dictionary_exhaustion_certified'})
        _need(type(mesh['mesh_intervals']) is int and mesh['mesh_intervals']==n and
              mesh['grid_step']==str(q) and
              mesh['euclidean_uniform_error_upper']==str(F(1,2*n)+q) and
              type(mesh['quantization_grid_points_per_axis']) is int and
              mesh['quantization_grid_points_per_axis']==2*q.denominator+1 and
              mesh['dictionary_exhaustion_certified'] is False,
              'incorrect/inflated analytic mesh lemma')
        return Verification(True,'ACCEPTED_ROBUST_FAMILY_TUBES',
             f'{len(raw_families)} families, {count_cells} parameter cells, {count_m1} exact contracted M1 witnesses; '
             f'mesh epsilon={str(F(1,2*n)+q)}, dictionary NOT exhausted; NO universal Moser proof')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError) as e:
        return Verification(False,'REJECTED',str(e)[:250])
