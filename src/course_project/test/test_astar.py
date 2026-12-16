from course_project.planning.A_star import AStarPlanner
from course_project.planning.grid import GridMap


def make_map(rows):
    values = {'#': 100, '?': -1, '.': 0}
    data = [values[char] for row in rows for char in row]
    return GridMap(data, len(rows[0]), len(rows), 1.0)


def test_straight_path():
    result = AStarPlanner().plan(make_map(['.....']), (0, 0), (4, 0))
    assert result.path == [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
    assert result.expanded == 5


def test_goes_around_wall_without_diagonals():
    grid = make_map(['..#..', '..#..', '.....'])
    path = AStarPlanner().plan(grid, (0, 0), (4, 0)).path
    assert len(path) == 9
    assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
               for a, b in zip(path, path[1:]))


def test_no_path():
    result = AStarPlanner().plan(make_map(['..#..']), (0, 0), (4, 0))
    assert not result.found


def test_occupied_goal():
    result = AStarPlanner().plan(make_map(['....#']), (0, 0), (4, 0))
    assert not result.found


def test_prefers_known_cells():
    grid = make_map(['.???.', '.....'])
    path = AStarPlanner().plan(grid, (0, 0), (4, 0)).path
    assert (2, 1) in path
