"""Untrusted W1 certificate producer; the independent checker is authoritative."""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_prover import make_certificate
from .moser_w0_prover import polygon_formula
from . import moser_w0_core as w0
from . import moser_w1_core as w1


def issue(source:dict)->dict:
    shape,families=w1.source_geometry(source)
    formula=polygon_formula(shape)
    results=[];cell_count=0;receipt_count=0
    for name,cells in families:
        out=[]
        for cell_interval,endpoints in cells:
            endpoint_records=[]
            for t,coords in endpoints:
                witness_receipts=[]
                for x,y in coords:
                    b=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
                    cert=make_certificate(formula,b,witness=(x,y))
                    if cert['claim']!='WITNESS_PROVED':
                        raise AssertionError('upstream M1 refused polygon vertex witness')
                    witness_receipts.append(cert)
                receipt_count+=len(coords)
                endpoint_records.append({'parameter':str(t),'transformed_vertices':[[str(x),str(y)] for x,y in coords],
                                         'm1_vertex_receipts':witness_receipts})
            out.append({'interval':[str(v) for v in cell_interval],'endpoints':endpoint_records})
            cell_count+=1
        results.append({'id':name,'cells':out})
    return {'schema':w1.SCHEMA,'scope':w1.SCOPE,'bridge':w1.BRIDGE,
            'source':source,'source_sha256':w0.digest(source),
            'polygon_area_exact':str(w0.polygon_area(shape)),
            'family_count':len(results),'cell_count':cell_count,
            'endpoint_witness_count':receipt_count,'families':results,
            'claim':w1.CLAIM,'forall_parameters_in_declared_families':True,
            'exists_isometry_per_parameter':True,'covers_all_unit_length_curves':False,
            'global_moser_proved':False,'external_bound_improved':False,'lean_machine_checked':False}
