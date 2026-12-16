from course_project.planning.grid import GridMap
from course_project.planning.smooth import smooth
import pytest

GRID = GridMap([0] * 100, 10, 10, 1.0)
LINE = [(i + 0.5, 0.5) for i in range(9)]


def test_modes_differ():
    assert smooth(GRID, LINE, 'disabled') == LINE
    assert len(smooth(GRID, LINE, 'one_iteration')) == 5
    assert smooth(GRID, LINE, 'changes_cease') == [LINE[0], LINE[-1]]


def test_does_not_cut_through_wall():
    data = [0] * 100
    data[1 * 10 + 1] = 100
    grid = GridMap(data, 10, 10, 1.0)
    path = [(0.5, 1.5), (0.5, 0.5), (1.5, 0.5), (2.5, 0.5), (2.5, 1.5)]
    result = smooth(grid, path, 'changes_cease')
    assert len(result) > 2


def test_unknown_mode():
    with pytest.raises(ValueError):
        smooth(GRID, LINE, 'twice')
