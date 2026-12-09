"""Untrusted W3 finite-grid producer; output requires independent W3 checker."""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_formula import Affine,AllOf
from .m1_prover import make_certificate
from . import moser_w0_core as w0
from . import moser_w3_core as w3


def margin_formula(polygon,radius):
    f=None
    for a,b,c in w3.margin_halfplanes(polygon,radius):
        atom=Affine((a,b),c,'le')
        f=atom if f is None else AllOf(f,atom)
    return f


def issue(source):
    polygon,n,q,budget=w3.read_source(source)
    paths=w3.grid_dictionary(n,q)
    processed=min(len(paths),budget)
    points=w3.points_in_prefix(paths,processed)
    epsilon=F(1,2*n)+q
    f=margin_formula(polygon,epsilon)
    positives=[]; negatives=[]
    for x,y in points:
        c=w3.clearance(polygon,(x,y))
        if c>=epsilon:
            host=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
            proof=make_certificate(f,host,witness=(x,y))
            if proof['claim']!='WITNESS_PROVED':
                raise RuntimeError('AGPM-M1 did not certify the contracted polygon point')
            positives.append({'point':[str(x),str(y)],'linf_clearance':str(c),'m1_witness':proof})
        else:
            negatives.append({'point':[str(x),str(y)],'linf_clearance':str(c)})
    exhausted=processed==len(paths)
    full=exhausted and len(negatives)==0
    if not exhausted: outcome='NOT_EXHAUSTED'
    elif negatives: outcome='INSUFFICIENT_IDENTITY_PLACEMENT'
    else: outcome='COARSE_NORMALIZED_CLASS_COVER_CERTIFIED'
    return {
      'schema':w3.SCHEMA,'scope':w3.SCOPE,'bridge':w3.BRIDGE,
      'source':source,'source_sha256':w0.digest(source),
      'dictionary':{'mesh_intervals':n,'grid_step':str(q),'epsilon':str(epsilon),
                    'total_paths':len(paths),'processed_paths':processed,
                    'all_paths_sha256':w0.digest(w3.path_records(paths)),
                    'processed_prefix_sha256':w0.digest(w3.path_records(paths[:processed])),
                    'unique_processed_vertices':len(points),'exhausted':exhausted,
                    'overapproximation_not_all_length_one_paths':True},
      'container_area_exact':str(w0.polygon_area(polygon)),
      'accepted_vertices':positives,'insufficient_margin_vertices':negatives,
      'accepted_m1_count':len(positives),'insufficient_margin_count':len(negatives),
      'outcome':outcome,'all_curve_parameters_covered':full,
      'all_placements_in_SE2':True,'reflection_used':False,
      'geometry_optimality_proved':False,'competitive_moser_upper_bound_proved':False,
      'counterexample_to_moser':False,'machine_formally_proved':False,
      'note':'One normalized arclength parametrization per unit-length curve; fixed identity placement only. Exhaustive toy square is a noncompetitive universal upper bound, not an optimum.'
    }
