import math

from course_project.utils.geometry import distance, heading
import pytest


def test_distance():
    assert distance((0.0, 0.0), (3.0, 4.0)) == pytest.approx(5.0)


def test_heading():
    assert heading((0.0, 0.0), (0.0, 1.0)) == pytest.approx(math.pi / 2)
