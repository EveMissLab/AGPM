"""Read fixed falsification receipt; no randomized scan or rewriting at release check."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]

def run():
    r=json.loads((ROOT/'evidence/M18_STRESS_FALSIFICATION.json').read_text('utf8'))
    if r!={'schema':'agpm-m18-stress-falsification-v1','seed':20261116,'total_sources':45,'certified':29,
            'unknown':3,'budget_skipped':13,'true_certificates':16,'forged_opposite_rejected':29,
            'rational_points_checked':2315,'kind':'FALSIFICATION_ONLY_NOT_A_PROOF','rh_proved':False,'general_cad':False}:
        raise ValueError('FALSIFICATION_RECEIPT_TAMPERED')
    print('M18_FALSIFICATION_RECEIPT: PASS | 45 sources | 29 certified | 3 UNKNOWN | 13 outside stress budget | grid=2315 | NOT_MATHEMATICAL_PROOF')

if __name__=='__main__':run()
