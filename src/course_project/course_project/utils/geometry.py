import math

def distance(a, b):
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)

def heading(a, b):
    """in radians"""
    return math.atan2(b[1] - a[1], b[0] - a[0])