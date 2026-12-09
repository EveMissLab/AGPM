from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.producer import produce,canonical


def run():
    j=json.loads((ROOT/'evidence/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
    for item in j['cases']:
        doc=json.loads((ROOT/'fixtures'/(item['source_id']+'.json')).read_text('utf8'))
        got=canonical(produce(doc));old=canonical(item['receipt'])
        if got!=old:raise ValueError('M18_NONDETERMINISTIC_RECEIPT_'+item['source_id'])
    print('M18_DETERMINISM: PASS | source_receipts='+str(len(j['cases']))+' | canonical_byte_identical=true')

if __name__=='__main__':run()
