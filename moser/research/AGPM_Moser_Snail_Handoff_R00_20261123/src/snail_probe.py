"""AGPM/Moser 'one fold then coil' *numerical hypothesis probe*.

THIS IS NOT A PROOF OF A UNIVERSAL MOSER COVER OR AN OPTIMUM.
Everything beyond standard Euclidean identities is a floating point/
polygonal approximation. Exhaustive SE(2) placement is not attempted.

The container's generator centerline may have length > 1: it is NOT the worm.
Every test worm is a separate unit-length rigid geometric object.
"""
from __future__ import annotations

import argparse
import csv
import json
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
from typing import Any

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

Point2 = tuple[float, float]
MODES = ('direct_coil', 'single_fold_coil', 'two_fold_coil')


def polyline_length(points: list[Point2]) -> float:
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def _append_to_budget(out: list[Point2], values: list[Point2], remaining: float) -> float:
    """Append a path, linearly truncating its last used segment at arclength."""
    if not values or remaining <= 1e-13:
        return remaining
    if hypot(out[-1][0]-values[0][0], out[-1][1]-values[0][1]) > 1e-7:
        raise ValueError('generator path is disconnected')
    for p in values[1:]:
        q = out[-1]
        d = hypot(p[0]-q[0], p[1]-q[1])
        if d <= 1e-14:
            continue
        if d >= remaining:
            u = remaining / d
            out.append((q[0] + u*(p[0]-q[0]), q[1] + u*(p[1]-q[1])))
            return 0.0
        out.append(p)
        remaining -= d
    return remaining


def generator_parts(
    folds: int, budget: float = 2.4, fold_radius: float = 0.07,
    fold_leg: float = 0.20, spiral_radius: float = 0.32,
    pitch: float = 0.026, min_radius: float = 0.03,
    step: float = 0.023,
) -> list[list[Point2]]:
    """1-unit initial straight corridor, 0/1/2 hairpins, tangent-matched coil.

    Length matching is on the discretized centerline (within 1e-9), allowing
    fairly comparing 0, 1 and 2 folds at the same generator length budget.
    """
    if folds not in (0, 1, 2):
        raise ValueError('the demo intentionally supports only folds 0, 1, 2')
    if min(budget - 1.0, fold_radius, fold_leg, spiral_radius, pitch, min_radius, step) <= 0:
        raise ValueError('invalid model parameters')
    if min_radius >= spiral_radius:
        raise ValueError('spiral min_radius must be less than spiral_radius')
    parts: list[list[Point2]] = [[(0.0, 0.0), (1.0, 0.0)]]
    remaining = budget - 1.0
    p = (1.0, 0.0)
    direction = 1.0
    for k in range(folds):
        if direction == 1.0:
            center = (p[0], p[1] + fold_radius)
            angles = np.linspace(-pi/2, pi/2, 65)
        else:
            center = (p[0], p[1] - fold_radius)
            angles = np.linspace(pi/2, 3*pi/2, 65)
        arc = [(center[0]+fold_radius*cos(float(t)),
                center[1]+fold_radius*sin(float(t))) for t in angles]
        arc[0] = p
        # Circle's end tangent has reversed sign.
        end = arc[-1]
        direction = -direction
        nxt = (end[0] + direction * fold_leg, end[1])
        path = arc + [nxt]
        arclen = polyline_length(path)
        if arclen >= remaining:
            raise ValueError('fold budget consumes the entire spine')
        parts.append(path)
        remaining -= arclen
        p = nxt

    # Raw shrinking Archimedean spiral, with tangent rotated to the current
    # straight continuation. This uses no worm deformation/placement.
    tmax = (spiral_radius-min_radius)/pitch
    steps = int(tmax/step)+1
    raw: list[Point2] = []
    for j in range(steps+1):
        t = min(j*step, tmax)
        r = spiral_radius-pitch*t
        raw.append((r*cos(t), r*sin(t)))
    if raw[-1] != (min_radius*cos(tmax), min_radius*sin(tmax)):
        raw.append((min_radius*cos(tmax), min_radius*sin(tmax)))
    phi0 = atan2(spiral_radius, -pitch)
    rot = (0.0 if direction > 0 else pi) - phi0
    cr, sr = cos(rot), sin(rot)
    off = raw[0]
    fitted = []
    for x, y in raw:
        x -= off[0]
        y -= off[1]
        fitted.append((p[0]+cr*x-sr*y, p[1]+sr*x+cr*y))
    fitted[0] = p
    clipped = [p]
    remaining = _append_to_budget(clipped, fitted, remaining)
    if remaining > 5e-6:
        raise ValueError('spiral exhausted before using requested length budget')
    parts.append(clipped)
    got = sum(polyline_length(part) for part in parts)
    if abs(got-budget) > 1e-7:
        raise AssertionError(f'generator budget mismatch: {got} != {budget}')
    return parts


def build_candidate(mode: str, thickness: float = 0.060,
                    budget: float = 2.4, quad_segs: int = 24) -> dict[str, Any]:
    if thickness <= 0:
        raise ValueError('thickness must be positive')
    if mode == 'disk_anchor':
        geom = Point(0, 0).buffer(0.5, quad_segs=quad_segs)
        return dict(mode=mode, shape=geom, component_areas=[geom.area],
                    generator_length=None, fold_count=None)
    if mode == 'rectangle_anchor':
        geom = Polygon([(-.5,-.29),(.5,-.29),(.5,.29),(-.5,.29)])
        return dict(mode=mode, shape=geom, component_areas=[geom.area],
                    generator_length=None, fold_count=None)
    if mode not in MODES:
        raise ValueError(f'unsupported mode: {mode}')
    fold_count = MODES.index(mode)
    parts = generator_parts(fold_count, budget=budget)
    # The true geometric object is the UNION, not the sum of swept components.
    components = [LineString(p).buffer(thickness, quad_segs=quad_segs) for p in parts]
    geom = unary_union(components)
    if not geom.is_valid or geom.is_empty:
        raise RuntimeError('invalid generated container geometry')
    return dict(mode=mode, shape=geom,
                component_areas=[x.area for x in components],
                generator_length=sum(polyline_length(p) for p in parts),
                fold_count=fold_count, parts=parts)


def _normalize_to_unit_length(points: list[Point2]) -> list[Point2]:
    length = polyline_length(points)
    if length <= 1e-12:
        raise ValueError('worm path degenerate')
    return [(x/length,y/length) for x, y in points]


def unit_worms() -> dict[str, list[Point2]]:
    v90 = [(0,0),(.5,0),(.5,.5)]
    v120 = [(0,0),(.5,0),(.25, (3**.5)/4)]
    square_u = [(0,0),(1/3,0),(1/3,1/3),(0,1/3)]
    z = [(0,0),(1/3,0),(1/3,1/3),(2/3,1/3)]
    closed_sq = [(0,0),(.25,0),(.25,.25),(0,.25),(0,0)]
    t = np.linspace(0, 2.6*pi, 19)
    spiral = [((.30 - .018*float(a))*cos(float(a)),
               (.30 - .018*float(a))*sin(float(a))) for a in t]
    out = {
        'unit_segment': [(0,0),(1,0)],
        'V_right': v90,
        'V_equilateral': v120,
        'U_square_three_edges': square_u,
        'Z_three_edges': z,
        'closed_square_perimeter1': closed_sq,
        'spiral_polyline': _normalize_to_unit_length(spiral),
    }
    for key, curve in out.items():
        length = polyline_length(curve)
        if abs(length-1.0)>1e-10:
            raise AssertionError(f'non-unit worm {key}: length {length}')
    return out


def arclength_midpoint(points: list[Point2]) -> Point2:
    half=polyline_length(points)/2
    length=0.0
    for p,q in zip(points,points[1:]):
        d=hypot(q[0]-p[0],q[1]-p[1])
        if length + d >= half and d:
            t=(half-length)/d
            return p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])
        length+=d
    return points[-1]


def _placement(points: list[Point2], angle: float,
               tx: float, ty: float) -> list[Point2]:
    c,s=cos(angle),sin(angle)
    return [(c*x-s*y+tx,s*x+c*y+ty) for x,y in points]


def find_placement(cover, worm: list[Point2], angles: int=16,
                   grid: int=7, is_disk: bool=False,
                   generator_unit_arm: bool=False) -> dict[str, Any]:
    """Finite numeric search. Absence of witness IS NOT an impossibility proof."""
    if grid < 1 or angles < 1:
        raise ValueError('angles and grid must be positive')
    # Exact geometric construction witness for the generator's unit arm.
    if generator_unit_arm and len(worm)==2 and worm[0]==(0,0) and worm[1]==(1,0):
        if cover.buffer(1e-9).covers(LineString(worm)):
            return dict(status='FOUND_SAMPLE',kind='generator_straight_arm',
                        angle=0.0,translation=[0.0,0.0],checks=1)
    # A known *analytic* witness for any length-one curve in disk radius 1/2.
    if is_disk:
        mid=arclength_midpoint(worm)
        transformed=_placement(worm,0.0,-mid[0],-mid[1])
        if cover.buffer(1e-9).covers(LineString(transformed)):
            return dict(status='FOUND_SAMPLE',kind='arclength_midpoint',
                        angle=0.0,translation=[-mid[0],-mid[1]],checks=1)
    prepared=prep(cover.buffer(1e-9))
    xmin,ymin,xmax,ymax=cover.bounds
    for j in range(angles):
        ang=2*pi*j/angles
        cr,sr=cos(ang),sin(ang)
        rotated=[(cr*x-sr*y,sr*x+cr*y) for x,y in worm]
        rx0=min(x for x,y in rotated)
        rx1=max(x for x,y in rotated)
        ry0=min(y for x,y in rotated)
        ry1=max(y for x,y in rotated)
        tx0,tx1=xmin-rx0,xmax-rx1
        ty0,ty1=ymin-ry0,ymax-ry1
        if tx1+1e-12<tx0 or ty1+1e-12<ty0:
            continue
        # Crossed grid + endpoint placements; all reproducible.
        for ty in np.linspace(ty0,ty1,grid):
            for tx in np.linspace(tx0,tx1,grid):
                placed=LineString([(x+float(tx),y+float(ty)) for x,y in rotated])
                if prepared.covers(placed):
                    return dict(status='FOUND_SAMPLE',kind='grid_search',
                                angle=ang,translation=[float(tx),float(ty)],
                                checks=(j+1)*grid*grid)
    return dict(status='NOT_FOUND_IN_SAMPLE',kind='inconclusive',
                angles=angles,grid=grid,
                checks_upper=angles*grid*grid)


def _render_one(cover, path: Path, title: str) -> None:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax=plt.subplots(figsize=(5,5),dpi=150)
    shapes=list(cover.geoms) if hasattr(cover,'geoms') else [cover]
    for poly in shapes:
        if hasattr(poly,'exterior'):
            xs,ys=poly.exterior.xy
            ax.fill(xs,ys,alpha=.65)
            for hole in poly.interiors:
                hx,hy=hole.xy
                ax.fill(hx,hy,facecolor='white')
    ax.set_aspect('equal',adjustable='box')
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_title(title)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def run_experiment(*, thickness=.060,budget=2.4,angles=12,grid=6,
                   output: Path | None=None, figure_dir:Path|None=None,
                   shape_dir:Path|None=None) -> dict[str, Any]:
    candidates=[build_candidate(mode,thickness=thickness,budget=budget)
                for mode in (*MODES,'disk_anchor','rectangle_anchor')]
    worms=unit_worms()
    items=[]
    for item in candidates:
        shape=item['shape']
        placement={name:find_placement(shape,worm,angles,grid,
                       is_disk=item['mode']=='disk_anchor',
                       generator_unit_arm=item['fold_count'] is not None)
                   for name,worm in worms.items()}
        found=sum(p['status']=='FOUND_SAMPLE' for p in placement.values())
        total_component_area=sum(item['component_areas'])
        record={
          'mode':item['mode'], 'fold_count':item['fold_count'],
          'generator_spine_length':item['generator_length'],
          'thickness':thickness if item['fold_count'] is not None else None,
          'union_area_numeric':shape.area,
          'convex_hull_area_numeric':shape.convex_hull.area,
          'sum_component_areas_numeric':total_component_area,
          'overcount_excess_numeric':max(0.0,total_component_area-shape.area),
          'finite_worm_witnesses_found':found,
          'finite_worms_count':len(worms),
          'placements':placement,
          'universality_proved':False, 'optimum_proved':False,
        }
        items.append(record)
        print(f"{item['mode']:<22} union={shape.area:.6f} hull={shape.convex_hull.area:.6f} "
              f"finite-grid-witnesses={found}/{len(worms)}")
        if figure_dir:
            _render_one(shape,figure_dir / (item['mode']+'.png'),item['mode'])
        if shape_dir:
            shape_dir.mkdir(parents=True,exist_ok=True)
            (shape_dir/(item['mode']+'.wkt')).write_text(shape.wkt+'\n','utf-8')
    result={
      'schema':'agpm-moser-snail-r00-numerical-probe-v1',
      'warning':'Finite floating-point grid search only; NOT_FOUND does not imply UNSAT; no Moser universality or global optimum proved',
      'length_convention':'All test worms have length 1. Container generator centerlines have separate budget B.',
      'model':{'thickness':thickness,'generator_budget':budget,
               'angles':angles,'translation_grid_count_per_axis':grid},
      'results':items,
    }
    if output:
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf-8')
        csv_path=output.with_suffix('.csv')
        with csv_path.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=['mode','fold_count','generator_spine_length',
                'union_area_numeric','convex_hull_area_numeric',
                'overcount_excess_numeric','finite_worm_witnesses_found',
                'finite_worms_count'])
            w.writeheader()
            for r in items:
                w.writerow({k:r[k] for k in w.fieldnames})
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--thickness',type=float,default=.060)
    p.add_argument('--budget',type=float,default=2.4)
    p.add_argument('--angles',type=int,default=12)
    p.add_argument('--grid',type=int,default=6)
    p.add_argument('--output',type=Path,default=Path('results/benchmark.json'))
    p.add_argument('--figure-dir',type=Path,default=Path('figures'))
    p.add_argument('--shape-dir',type=Path,default=Path('results/shapes'))
    args=p.parse_args()
    run_experiment(thickness=args.thickness,budget=args.budget,
      angles=args.angles,grid=args.grid,output=args.output,
      figure_dir=args.figure_dir,shape_dir=args.shape_dir)

if __name__=='__main__':
    main()
