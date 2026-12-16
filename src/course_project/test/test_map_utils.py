from course_project.planning.grid import GridMap
from course_project.planning.map_utils import (
    closest_segment, expand_to_include, nearest_free, path_is_blocked)


def make_map(obstacle=None):
    data = [0] * 100
    if obstacle:
        data[obstacle[1] * 10 + obstacle[0]] = 100
    return GridMap(data, 10, 10, 1.0)


def test_expand_keeps_world_positions():
    grid = expand_to_include(make_map((2, 3)), [(-4.0, 15.0)])
    assert grid.is_occupied(grid.world_to_cell(2.5, 3.5))
    assert grid.is_unknown(grid.world_to_cell(-4.0, 15.0))


def test_nearest_free():
    grid = make_map((5, 5))
    assert nearest_free(grid, (5, 5), 2) in [(4, 5), (6, 5), (5, 4), (5, 6)]


def test_nearest_free_returns_same_cell_when_free():
    assert nearest_free(make_map((5, 5)), (2, 2), 2) == (2, 2)


def test_nearest_free_none_when_nothing_in_radius():
    grid = GridMap([100] * 100, 10, 10, 1.0)
    assert nearest_free(grid, (5, 5), 2) is None


def test_blocked_path():
    points = [(0.5, 5.5), (2.5, 5.5), (8.5, 5.5)]
    assert path_is_blocked(make_map((5, 5)), points)
    assert not path_is_blocked(make_map((5, 7)), points)


def test_blocked_single_long_segment():
    assert path_is_blocked(make_map((5, 5)), [(0.5, 5.5), (8.5, 5.5)])


def test_closest_segment_picks_nearest():
    points = [(0.0, 0.0), (4.0, 0.0), (4.0, 4.0)]
    assert closest_segment(points, (2.0, 0.5)) == 0
    assert closest_segment(points, (3.5, 3.0)) == 1


def test_closest_segment_clamps_to_segment_ends():
    points = [(0.0, 0.0), (2.0, 0.0), (2.0, 5.0)]
    assert closest_segment(points, (2.5, 1.0)) == 1


def test_closest_segment_zero_length_segment():
    points = [(1.0, 1.0), (1.0, 1.0), (5.0, 1.0)]
    assert closest_segment(points, (4.0, 1.5)) == 1