"""Reference run: python scripts/run_agpm_m0.py [output.json]."""
from __future__ import annotations
import sys, json
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from eml_t2a.agpm import *


def main():
    pi=certified_pi(12)
    O=(F(0), F(0))
    b0=RationalBox(((F(0),F(1)),(F(0),F(1))))
    b1=RationalBox(((F(4),F(5)),(F(0),F(1))))
    b2=RationalBox(((F(4),F(8)),(F(0),F(4))))
    cases={
        'empty_r1':outer_box_shell(b0,O,1,pi).as_record(),
        'full_r1':outer_box_shell(b1,O,1,pi).as_record(),
        'witness_r1':witness_in_box_outer((F(4),F(1)),b2,O,1,pi).as_record(),
        'inner_r1':inner_point_shell((F(4,5),F(0)),O,F(1),1,pi).as_record(),
        'rejected_half_open_endpoint':witness_in_box_outer((F(8),F(1)),b2,O,1,pi).as_record(),
    }
    record={
        'project':'EML-T2A / AGPM-M0',
        'scope':'FINITE_GEOMETRY_ONLY',
        'rh_proved':False,
        'grh_proved':False,
        'mechanical_formal_proof':False,
        'pi_bound_terms':pi.terms,
        'pi_lower':str(pi.lower),
        'pi_upper':str(pi.upper),
        'cases':cases,
    }
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'evidence/AGPM_M0_REFERENCE_REPLAY.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('wrote',path)
    print('statuses', {k:v['status'] for k,v in cases.items()})

if __name__=='__main__':main()
