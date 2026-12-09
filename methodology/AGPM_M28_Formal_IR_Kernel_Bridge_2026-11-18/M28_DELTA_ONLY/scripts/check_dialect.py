"""Check no forbidden proof holes in Lean sources. NOT a Lean parser/compiler."""
from __future__ import annotations
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BAD=(r'\bsorry\b',r'\baxiom\s+[A-Za-z_]',r'\bnative_decide\b',r'\bunsafe\s+theorem\b',r'\badmit\b')
def run():
    files=list((ROOT/'lean').rglob('*.lean'))
    for p in files:
        s=p.read_text('utf-8')
        code='\n'.join(z.split('--',1)[0] for z in s.splitlines())
        for token in BAD:
            if re.search(token,code):raise ValueError('FORBIDDEN_LEAN_TOKEN:'+p.name+':'+token)
    print(f'M28_LEAN_DIALECT: PASS | source_files={len(files)} | proof_holes=0 | NOT_A_COMPILER')
    return len(files)
if __name__=='__main__':run()
