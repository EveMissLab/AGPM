"""Untrusted W4 candidate producer; the W4 checker never imports this module."""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_prover import make_certificate
from . import moser_w0_core as w0
from . import moser_w3_core as w3
from . import moser_w3_prover as w3_prover
from . import moser_w4_core as w4


def issue(source):
    poly,n,q,budget,policy,rots=w4.read_source(source)
    paths=w3.grid_dictionary(n,q)
    processed=min(len(paths),budget)
    eps=F(1,2*n)+q
    pending=[];missing=[];used_points=set()
    for i,path in enumerate(paths[:processed]):
        found=w4.choose(path,rots,poly,eps)
        if found is None:
            missing.append(i)
        else:
            j,(tx,ty,moved)=found
            pending.append((i,j,tx,ty,moved))
            used_points.update(moved)
    unique=tuple(sorted(used_points))
    lookup={p:i for i,p in enumerate(unique)}
    f=w3_prover.margin_formula(poly,eps)
    witnesses=[]
    for p in unique:
        x,y=p
        host=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
        cert=make_certificate(f,host,witness=p)
        if cert['claim']!='WITNESS_PROVED':
            raise RuntimeError('M1 failed to certify translated path vertex')
        witnesses.append({'point':[str(x),str(y)],'m1_witness':cert})
    placements=[{'path_index':i,'rotation_index':j,'translation':[str(tx),str(ty)],
                 'vertex_indices':[lookup[p] for p in moved]}
                for i,j,tx,ty,moved in pending]
    exhausted=processed==len(paths)
    covered=exhausted and not missing
    reflected=any(rots[entry['rotation_index']][2]==-1 for entry in placements)
    status=('NOT_EXHAUSTED' if not exhausted else
            'FINITE_CATALOG_INSUFFICIENT' if missing else
            'EXHAUSTIVE_MOTION_COVER_CERTIFIED')
    return {
      'schema':w4.SCHEMA,'scope':w4.SCOPE,'bridge':w4.BRIDGE,
      'source':source,'source_sha256':w0.digest(source),
      'dictionary':{'total_paths':len(paths),'processed_paths':processed,
                    'all_paths_sha256':w0.digest(w3.path_records(paths)),
                    'prefix_sha256':w0.digest(w3.path_records(paths[:processed])),
                    'epsilon':str(eps),'exhausted':exhausted,
                    'rounded_paths_are_length_one_not_guaranteed':True},
      'container_area_exact':str(w0.polygon_area(poly)),
      'placements':placements,'unplaced_path_indices':missing,
      'vertex_witnesses':witnesses,'agpm_m1_witness_count':len(witnesses),
      'reflection_used':reflected,'all_accepted_placements_in_SE2':not reflected,
      'outcome':status,'covers_all_normalized_1_lipschitz_curves':covered,
      'se2_cover_certified_by_this_receipt':covered and not reflected,
      'e2_cover_certified_by_this_receipt':covered,
      'optimal_moser_cover_proved':False,'competitive_moser_bound_proved':False,
      'finite_catalog_failure_is_counterexample':False,'lean_machine_checked':False,
      'note':'E2/SE2 refers to actual receipt witnesses; finite-catalog failure is not geometric nonexistence. The noncompetitive all-curves implication uses the separately stated chord/rounding lemma.'
    }
