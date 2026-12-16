from .map_utils import segment_is_free
MODES = ('disabled', 'one_iteration', 'changes_cease')

def one_pass(grid, points):
    result = [points[0]]
    i = 0
    while i < len(points) - 1:
        if i + 2 < len(points) and segment_is_free(grid, points[i], points[i + 2]):
            i += 2
        else:
            i += 1
        result.append(points[i])
    return result


def smooth(grid, points, mode):
    if mode not in MODES:
        raise ValueError(f'unknown smoothing mode: {mode}')
    points = list(points)
    if mode == 'disabled' or len(points) < 3:
        return points
    while True:
        shorter = one_pass(grid, points)
        if mode == 'one_iteration' or len(shorter) == len(points):
            return shorter
        points = shorter