from course_project.mission_logging.metrics import (
    count_transitions, count_turns, path_length)


def test_metrics():
    points = [(0, 0), (1, 0), (2, 0), (2, 1)]
    assert path_length(points) == 3.0
    assert count_turns(points) == 1
    assert count_transitions(points) == (3, 0)
