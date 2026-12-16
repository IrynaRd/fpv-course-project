import math

def path_length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

def count_turns(points, tolerance=1e-3):
    turns = 0
    for a, b, c in zip(points, points[1:], points[2:]):
        first = math.atan2(b[1] - a[1], b[0] - a[0])
        second = math.atan2(c[1] - b[1], c[0] - b[0])
        if abs(math.atan2(math.sin(second - first), math.cos(second - first))) > tolerance:
            turns += 1
    return turns

def count_transitions(cells):
    straight = diagonal = 0
    for a, b in zip(cells, cells[1:]):
        if a[0] != b[0] and a[1] != b[1]:
            diagonal += 1
        else:
            straight += 1
    return straight, diagonal