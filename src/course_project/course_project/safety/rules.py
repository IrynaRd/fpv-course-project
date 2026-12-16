import math

def min_distance_in_sector(ranges, angle_min, angle_increment, direction,
                           half_width, range_min, range_max):
    closest = math.inf
    for i, value in enumerate(ranges):
        angle = angle_min + i * angle_increment
        diff = math.atan2(math.sin(angle - direction), math.cos(angle - direction))
        if abs(diff) > half_width:
            continue
        if math.isfinite(value) and range_min <= value <= range_max:
            closest = min(closest, value)
    return closest


def obstacle_stop(distance, stopped, stop_distance, hysteresis=0.1):
    if stopped:
        return distance < stop_distance + hysteresis
    return distance < stop_distance


def is_stale(last_time, now, timeout):
    return last_time is not None and now - last_time > timeout

def is_critical(distance, critical_distance):
    """True when an obstacle is closer than critical_distance"""
    return distance < critical_distance