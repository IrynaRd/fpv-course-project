from course_project.mission.waypoints import Route
import pytest


def test_offsets_are_subtracted():
    route = Route((1.0, 2.0), [5.2, 7.8, 8.2, 5.8], [-0.1, 0.8, -0.4, -1.1])
    assert route.current == pytest.approx((-4.2, 2.1))


def test_route_finishes():
    route = Route((0.0, 0.0), [1, 2, 3, 4], [0, 0, 0, 0])
    for _ in range(4):
        route.advance()
    assert route.current is None


def test_short_route_rejected():
    with pytest.raises(ValueError):
        Route((0.0, 0.0), [1], [1])
