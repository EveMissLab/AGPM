"""Source-format validator: does not alter original Markdown bytes."""
import pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1]
paper=next((root/'paper').glob('*.md'))
b=paper.read_bytes()
assert b.startswith(b'# AGPM')
assert b'\r' not in b and b'\x00' not in b
s=b.decode('utf-8','strict')
assert '\\(' not in s and '\\)' not in s and '\\[' not in s and '\\]' not in s
# Pure delimiter-balance check; the scanned paper uses neither fenced code with dollars
# nor literal dollar signs outside math.
i=0; state=None; pairs={'inline':0,'display':0}
while i < len(s):
    if s[i]=='$':
        q='display' if s.startswith('$$',i) else 'inline'; n=2 if q=='display' else 1
        if state is None:state=q
        else:
            assert state==q, f'bad delimiter nesting at offset {i}: {state}/{q}'
            pairs[q]+=1;state=None
        i+=n
    else:i+=1
assert state is None
assert pairs['inline']>0 and pairs['display']>0
print(f'VALID UTF-8 LF; canonical $/$$ only; math pairs={pairs}; bytes={len(b)}')
