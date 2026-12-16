class Route:
    def __init__(self, start, dx, dy):
        if len(dx) != len(dy) or len(dx) < 4:
            raise ValueError('route needs at least 4 points, len(dx) == len(dy)')
        self.points = [(start[0] - x, start[1] - y) for x, y in zip(dx, dy)]
        self.index = 0

    @property
    def current(self):
        if self.index < len(self.points):
            return self.points[self.index]
        return None

    def advance(self):
        self.index += 1