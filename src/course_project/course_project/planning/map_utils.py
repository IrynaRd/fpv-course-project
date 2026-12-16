import math
from .grid import GridMap

def expand_to_include(grid, points, padding=1.0):
    res = grid.resolution
    cells = [grid.world_to_cell(*point) for point in points]
    pad = int(math.ceil(padding / res))
    min_col = min([0] + [c - pad for c, _ in cells])
    min_row = min([0] + [r - pad for _, r in cells])
    max_col = max([grid.width - 1] + [c + pad for c, _ in cells])
    max_row = max([grid.height - 1] + [r + pad for _, r in cells])
    width = max_col - min_col + 1
    height = max_row - min_row + 1

    data = [GridMap.UNKNOWN] * (width * height)
    for row in range(grid.height):
        start = (row - min_row) * width - min_col
        data[start:start + grid.width] = grid.data[
            row * grid.width:(row + 1) * grid.width]
    return GridMap(data, width, height, res,
                   grid.origin_x + min_col * res,
                   grid.origin_y + min_row * res,
                   grid.occupied_threshold)


def nearest_free(grid, cell, max_radius):
    if grid.is_traversable(cell):
        return cell
    offsets = sorted(
        ((dc, dr)
         for dc in range(-max_radius, max_radius + 1)
         for dr in range(-max_radius, max_radius + 1)),
        key=lambda item: math.hypot(*item))
    for dc, dr in offsets:
        candidate = (cell[0] + dc, cell[1] + dr)
        if grid.is_traversable(candidate):
            return candidate
    return None


def segment_is_free(grid, start, end):
    length = math.hypot(end[0] - start[0], end[1] - start[1])
    steps = max(1, int(math.ceil(length / (grid.resolution / 4))))
    for i in range(steps + 1):
        x = start[0] + (end[0] - start[0]) * i / steps
        y = start[1] + (end[1] - start[1]) * i / steps
        if not grid.is_traversable(grid.world_to_cell(x, y)):
            return False
    return True


def path_is_blocked(grid, points, ignore_radius=0.2):
    drone = points[0]
    for start, end in zip(points, points[1:]):
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        steps = max(1, int(math.ceil(length / (grid.resolution / 4))))
        for i in range(steps + 1):
            x = start[0] + (end[0] - start[0]) * i / steps
            y = start[1] + (end[1] - start[1]) * i / steps
            if math.hypot(x - drone[0], y - drone[1]) <= ignore_radius:
                continue
            if not grid.is_traversable(grid.world_to_cell(x, y)):
                return True
    return False


def closest_segment(points, position):
    def segment_distance(i):
        (ax, ay), (bx, by) = points[i], points[i + 1]
        dx, dy = bx - ax, by - ay
        length_sq = dx * dx + dy * dy
        t = 0.0
        if length_sq > 0:
            t = ((position[0] - ax) * dx + (position[1] - ay) * dy) / length_sq
            t = max(0.0, min(1.0, t))
        return math.hypot(position[0] - ax - t * dx, position[1] - ay - t * dy)

    return min(range(len(points) - 1), key=segment_distance)