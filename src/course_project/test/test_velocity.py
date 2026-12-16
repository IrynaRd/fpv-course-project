import math

from course_project.control.velocity import approach_speed, velocity_vector
import pytest


def test_speed_limits():
    assert approach_speed(5.0, 0.7, 0.15, 1.0) == 0.7
    assert approach_speed(0.5, 0.7, 0.15, 1.0) == pytest.approx(0.35)
    assert approach_speed(0.01, 0.7, 0.15, 1.0) == 0.15


def test_frame_offset():
    assert velocity_vector(1.0, 0.0, math.pi / 2) == pytest.approx((0.0, 1.0))
