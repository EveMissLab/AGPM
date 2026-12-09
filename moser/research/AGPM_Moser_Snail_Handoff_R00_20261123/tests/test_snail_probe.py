"""Unit tests for hypotheses and internal numeric consistency, NOT Moser proof."""
import importlib.util
from pathlib import Path
from math import pi
import pytest
from shapely.geometry import LineString

SCRIPT=Path(__file__).resolve().parents[1]/'src'/'snail_probe.py'
spec=importlib.util.spec_from_file_location('snail_probe',SCRIPT)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

@pytest.mark.parametrize('mode',mod.MODES)
def test_generator_budget_and_connected(mode):
    n=mod.MODES.index(mode)
    parts=mod.generator_parts(n)
    assert sum(mod.polyline_length(p) for p in parts)==pytest.approx(2.4,abs=1e-7)
    for a,b in zip(parts,parts[1:]):
        assert a[-1][0]==pytest.approx(b[0][0],abs=1e-8)
        assert a[-1][1]==pytest.approx(b[0][1],abs=1e-8)

@pytest.mark.parametrize('mode',mod.MODES)
def test_shape_contains_exact_unit_straight(mode):
    c=mod.build_candidate(mode)
    assert c['shape'].buffer(1e-9).covers(LineString([(0,0),(1,0)]))
    assert c['shape'].area>0
    assert c['shape'].area<=sum(c['component_areas'])+1e-8
    assert c['shape'].convex_hull.area>=c['shape'].area-1e-8

@pytest.mark.parametrize('mode',mod.MODES)
def test_fold_modes_are_topologically_valid(mode):
    c=mod.build_candidate(mode)
    assert c['shape'].is_valid
    assert c['generator_length']==pytest.approx(2.4,abs=1e-7)


def test_unit_worm_paths_are_unit_arclength():
    curves=mod.unit_worms()
    assert len(curves)>=6
    for points in curves.values():
        assert mod.polyline_length(points)==pytest.approx(1,abs=1e-10)


def test_analytic_disk_midpoint_witness():
    cover=mod.build_candidate('disk_anchor')['shape']
    for worm in mod.unit_worms().values():
        r=mod.find_placement(cover,worm,angles=1,grid=1,is_disk=True)
        assert r['status']=='FOUND_SAMPLE'
        assert r['kind']=='arclength_midpoint'
    assert cover.area==pytest.approx(pi/4,rel=0.0008)


def test_rectangle_area_and_not_circle():
    c=mod.build_candidate('rectangle_anchor')
    assert c['shape'].area==pytest.approx(0.58,abs=1e-12)
    assert c['shape'].area<pi/4


def test_negative_grid_is_not_unsat():
    cover=mod.build_candidate('single_fold_coil')['shape']
    status=mod.find_placement(cover,mod.unit_worms()['closed_square_perimeter1'],
                              angles=1,grid=1)['status']
    assert status in ('FOUND_SAMPLE','NOT_FOUND_IN_SAMPLE')
    assert status!='UNSAT'


def test_tiny_smoke(tmp_path):
    data=mod.run_experiment(angles=2,grid=2,output=tmp_path/'result.json',
                            figure_dir=None,shape_dir=None)
    assert len(data['results'])==5
    assert (tmp_path/'result.json').exists()
    assert (tmp_path/'result.csv').exists()
    assert all(not r['universality_proved'] and not r['optimum_proved']
               for r in data['results'])

@pytest.mark.parametrize('mode',mod.MODES)
def test_unit_segment_witness_is_found_without_grid_accident(mode):
    c=mod.build_candidate(mode)
    witness=mod.find_placement(c['shape'],mod.unit_worms()['unit_segment'],
                               angles=1,grid=1,generator_unit_arm=True)
    assert witness['status']=='FOUND_SAMPLE'
    assert witness['kind']=='generator_straight_arm'
