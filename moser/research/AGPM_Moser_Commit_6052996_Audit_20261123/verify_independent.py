#!/usr/bin/env python3
"""Independent exact-arithmetic spot audit for AGPM-Moser commit 6052996.
No AGPM imports, no external packages and no network access.
Checks only documented finite rational lemmas; not the full source proofs.
"""
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def hull(points):
    ps = sorted(set(points))
    if len(ps) <= 1:
        return ps
    lo, hi = [], []
    for p in ps:
        while len(lo) > 1 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(ps):
        while len(hi) > 1 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def area(poly):
    return abs(sum((poly[i][0] * poly[(i + 1) % len(poly)][1] -
                    poly[i][1] * poly[(i + 1) % len(poly)][0]
                    for i in range(len(poly))), Q(0))) / 2


def get_broadworm():
    lengths = [Q(11,50), Q(7,25), Q(7,25), Q(11,50)]
    turns = [Q(1,8), Q(22,15), Q(1,8)]
    assert sum(lengths, Q(0)) == 1
    p = [(Q(0), Q(0))]
    v = (Q(1), Q(0))
    for i, segment in enumerate(lengths):
        assert v[0]*v[0]+v[1]*v[1] == 1
        p.append((p[-1][0] + segment*v[0], p[-1][1] + segment*v[1]))
        if i < len(turns):
            t = turns[i]
            cosine, sine = (1-t*t)/(1+t*t), 2*t/(1+t*t)
            v = (v[0]*cosine-v[1]*sine, v[0]*sine+v[1]*cosine)
    assert len(p) == 5
    return hull(p)


def min_width_sq(poly):
    widths = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        m = max(abs(cross(a,b,p)) for p in poly)
        widths.append(m*m/(dx*dx+dy*dy))
    return min(widths)


NORMALS = [
    (Q(1),Q(0)), (Q(5,13),Q(12,13)), (Q(0),Q(1)),
    (Q(-5,13),Q(12,13)), (Q(-1),Q(0)),
    (Q(-5,13),Q(-12,13)), (Q(0),Q(-1)), (Q(5,13),Q(-12,13))
]
TOP = [Q(1,2),Q(23,50),Q(29,100),Q(23,50)]*2
BASE = {
    'narrow':[Q(1,2),Q(1,5),Q(1,8),Q(1,5)]*2,
    'sleek':[Q(1,2),Q(1,5),Q(1,10),Q(1,5)]*2,
}
H_LB = {'narrow':Q(94,165), 'sleek':Q(119,190)}
AREA_EXPECT = {'narrow':Q(17392807,40837500), 'sleek':Q(46825439,108300000)}


def section_polygon(name, h):
    s0 = BASE[name]
    supports = [x*(1-h)+y*h for x,y in zip(s0, TOP)]
    verts = []
    for i in range(8):
        (a,b), (c,d) = NORMALS[i], NORMALS[(i+1)%8]
        e, f = supports[i], supports[(i+1)%8]
        determinant = a*d-b*c
        assert determinant != 0
        x,y = (e*d-b*f)/determinant, (a*f-e*c)/determinant
        assert all(u*x+v*y <= z for (u,v),z in zip(NORMALS,supports))
        verts.append((x,y))
    return hull(verts), supports


def audit():
    broad = get_broadworm()
    wsq = min_width_sq(broad)
    assert wsq == Q(1075925150484804,5608231266015625)
    assert wsq > Q(219,500)**2
    output = {'commit':'605299624ed787b4f91af1094e69189a135df6ab',
              'unit_broadworm_hull_vertices':len(broad),
              'unit_broadworm_min_width_sq':str(wsq),
              'forced_width_rational_lower_bound': '219/500',
              'families':{}}
    # The 2021 published Wetzel sector is a *convex* universal cover of area pi/12.
    # By Archimedes pi < 22/7, its area is strictly less than 11/42.
    sector_area_upper = Q(11,42)
    for name, h in H_LB.items():
        poly, supports = section_polygon(name,h)
        computed = area(poly)
        assert computed == AREA_EXPECT[name]
        assert len(poly) == 8
        assert supports[2] == Q(219,1000)
        assert 2*supports[2] == Q(219,500)
        assert computed > sector_area_upper
        at_zero = area(section_polygon(name,Q(0))[0])
        at_one = area(section_polygon(name,Q(1))[0])
        assert at_one == Q(29,50)
        assert at_zero == {'narrow':Q(277,1500),'sleek':Q(479,3000)}[name]
        assert at_zero < computed < at_one
        output['families'][name] = {
            'h_lower_bound':str(h), 'area_K_h_lower':str(computed),
            'area_K_0':str(at_zero), 'area_K_1':str(at_one),
            'strict_area_gap_over_11_over_42':str(computed-sector_area_upper),
            'compare':'A(K_h*) >= A(K_h_lower) > 11/42 > pi/12 >= alpha_conv'
        }
    assert Q(56317067,98852325)>H_LB['narrow']
    assert Q(35647346,56914975)>H_LB['sleek']
    assert Q(219,1000)<Q(239,1000)
    return output


if __name__ == '__main__':
    result = audit()
    output_path = Path(__file__).resolve().parent/'results.json'
    output_path.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS: exact width, section area and rational comparison checks')
    for key, value in result['families'].items():
        print(key, value['area_K_h_lower'], float(Q(value['area_K_h_lower'])))
    print('RESULT_SHA256:', sha256(output_path.read_bytes()).hexdigest())
