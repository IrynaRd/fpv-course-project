import math

from course_project.safety.rules import is_stale, min_distance_in_sector, obstacle_stop, is_critical


def test_only_sector_counts():
    ranges = [0.3, 2.0, math.inf]
    closest = min_distance_in_sector(
        ranges, -math.pi / 2, math.pi / 2, 0.0, 0.5, 0.1, 10.0)
    assert closest == 2.0


def test_hysteresis():
    assert obstacle_stop(0.45, False, 0.5)
    assert obstacle_stop(0.55, True, 0.5)
    assert not obstacle_stop(0.65, True, 0.5)


def test_stale():
    assert not is_stale(None, 10.0, 1.0)
    assert is_stale(5.0, 10.0, 1.0)


def test_critical_distance():
    assert is_critical(0.54, 0.55)
    assert not is_critical(0.55, 0.55)
    assert not is_critical(math.inf, 0.55)