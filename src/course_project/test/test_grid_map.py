from course_project.planning.grid import GridMap
import pytest


def make_map(size=11, obstacle=None, resolution=0.1):
    data = [0] * (size * size)
    if obstacle is not None:
        col, row = obstacle
        data[row * size + col] = 100
    return GridMap(data, size, size, resolution, origin_x=-1.0, origin_y=-1.0)


def test_world_to_cell_and_back():
    grid = make_map()
    assert grid.world_to_cell(-0.95, -0.75) == (0, 2)
    assert grid.cell_to_world((0, 2)) == pytest.approx((-0.95, -0.75))


def test_outside_map_is_not_traversable():
    grid = make_map()
    assert not grid.is_traversable((-1, 0))
    assert not grid.is_traversable((11, 0))


def test_inflate_blocks_cells_within_margin():
    grid = make_map(obstacle=(5, 5)).inflate(0.2)
    assert grid.is_occupied((7, 5))
    assert not grid.is_occupied((8, 5))
    assert not grid.is_occupied((7, 7))


def test_inflate_keeps_source_map():
    grid = make_map(obstacle=(5, 5))
    grid.inflate(0.2)
    assert not grid.is_occupied((6, 5))


def test_inflate_near_border():
    grid = make_map(obstacle=(0, 0)).inflate(0.2)
    assert grid.is_occupied((2, 0))


def test_wrong_data_size():
    with pytest.raises(ValueError):
        GridMap([0, 0], 3, 3, 0.1)
