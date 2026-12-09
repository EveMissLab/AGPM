"""Create/check machine-readable finite-example evidence without floating point."""
import json,sys
from pathlib import Path
from fractions import Fraction as Q
from exact_geometry import pt,T,S,RECT,area,anchor_bounds
root=Path(__file__).resolve().parents[1]
path=root/'certificates'/'r02_exact_examples.json'
data={
    'research_version':'R02/v0.1.0',
    'scope':'finite exact sanity examples, not global Moser theorem proof',
    'rational_triangle_anchor_area':str(area(T)),
    'rational_line_and_anchor_hull_area':str(area(T+S)),
    'rational_rectangle_area':str(area(RECT)),
    'parent_zip_sha256':'3ab1d45902c02f0fc74ba0aaada707fc685c470ba63288d5f99e88bcf9ac02df',
    'samples':[{'point': [str(p[0]),str(p[1])], 'bounds_hold':anchor_bounds((p,))} for p in (pt(3,7),pt(Q(17,11),Q(-19,7)),pt(Q(-2,9),Q(7,3)))]
}
raw=json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
if '--check' in sys.argv:
    assert path.read_text(encoding='utf-8')==raw, 'certificate mismatch'
    print('CERTIFICATE exactly regenerated')
else:
    path.write_text(raw,encoding='utf-8',newline='\n')
    print('CERTIFICATE written')
