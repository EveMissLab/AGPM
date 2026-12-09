"""Untrusted W2 producer; W2 checker validates geometry and AGPM-M1 receipts."""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_formula import Affine, AllOf
from .m1_prover import make_certificate
from .moser_w0_core import digest, polygon_area
from . import moser_w1_core as w1
from . import moser_w1_prover as w1p
from . import moser_w2_core as w2


def margin_formula(polygon,r):
    terms=[Affine((cx,cy),bias,'le') for cx,cy,bias in w2.contracted_halfplanes(polygon,r)]
    f=terms[0]
    for a in terms[1:]: f=AllOf(f,a)
    return f


def issue(source:dict)->dict:
    outer,tubes,plan=w2.parse_source(source)
    w1_cert=w1p.issue(source['w1_source'])
    families=[];total_cells=0;total_witnesses=0;orientation_reversing=0;positive_radii=0
    for raw,(_,radii) in zip(source['w1_source']['families'],tubes):
        fam=w1.parse_family(raw)
        cells=[]
        for (ab,motion),rho in zip(fam[4],radii):
            if motion[2]==-1:orientation_reversing+=1
            if rho>0:positive_radii+=1
            frm=margin_formula(outer,rho)
            endpoints=[]
            for t in ab:
                vertices=w1.moved_vertices(fam,t,motion)
                endpoint_clearances=[w2.clearance(outer,p) for p in vertices]
                if min(endpoint_clearances)<rho:
                    raise ValueError('insufficient exact tube margin for '+fam[0]+' at '+str(t))
                certs=[]
                for x,y in vertices:
                    box=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
                    receipt=make_certificate(frm,box,witness=(x,y))
                    if receipt['claim']!='WITNESS_PROVED':
                        raise RuntimeError('AGPM-M1 failed to certify margin witness')
                    certs.append(receipt)
                total_witnesses+=len(certs)
                endpoints.append({'parameter':str(t),'vertices':[[str(x),str(y)] for x,y in vertices],
                                  'minimum_linf_clearance':str(min(endpoint_clearances)),
                                  'm1_margin_witnesses':certs})
            cells.append({'interval':[str(v) for v in ab], 'radius':str(rho), 'endpoints':endpoints})
            total_cells+=1
        families.append({'id':fam[0],'cells':cells})
    n,q,eps=plan
    return {'schema':w2.SCHEMA,'scope':w2.SCOPE,'bridge':w2.BRIDGE,
            'source':source,'source_sha256':digest(source),
            'w1_certificate':w1_cert,'container_area_exact':str(polygon_area(outer)),
            'family_count':len(families),'cell_count':total_cells,'m1_margin_witness_count':total_witnesses,
            'orientation_reversing_cell_count':orientation_reversing,
            'positive_radius_cell_count':positive_radii,'all_placements_in_SE2':orientation_reversing==0,
            'families':families,
            'mesh_lemma':{'mesh_intervals':n,'grid_step':str(q), 'euclidean_uniform_error_upper':str(eps),
                          'quantization_grid_points_per_axis':2*q.denominator+1,
                          'dictionary_exhaustion_certified':False},
            'claim':w2.CLAIM, 'forall_declared_parameters':True,
            'forall_paths_in_declared_uniform_tubes':True,
            'all_unit_length_curves_covered':False,'complete_finite_net_certified':False,
            'global_moser_proved':False,'external_bound_improved':False,'lean_machine_checked':False}
