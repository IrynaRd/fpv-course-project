import math

def approach_speed(remaining, max_speed, min_speed, slowdown_distance):
    if remaining >= slowdown_distance:
        return max_speed
    return max(min_speed, max_speed * remaining / slowdown_distance)

def velocity_vector(speed, heading, frame_offset=0.0):
    angle = heading + frame_offset
    return speed * math.cos(angle), speed * math.sin(angle)
