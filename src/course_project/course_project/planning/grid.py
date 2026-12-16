import math

class GridMap:
    UNKNOWN = -1
    OCCUPIED = 100

    def __init__(self, data, width, height, resolution,
                 origin_x=0.0, origin_y=0.0, occupied_threshold=65):
        if len(data) != width * height:
            raise ValueError('data size does not match width * height')
        if resolution <= 0:
            raise ValueError('resolution must be positive')
        self.data = list(data)
        self.width = width
        self.height = height
        self.resolution = resolution
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.occupied_threshold = occupied_threshold

    def world_to_cell(self, x, y):
        col = math.floor((x - self.origin_x)/self.resolution)
        row = math.floor((y - self.origin_y)/self.resolution)
        return col, row

    def cell_to_world(self, cell):
        col, row = cell
        x = self.origin_x + (col + 0.5) * self.resolution
        y = self.origin_y + (row + 0.5) * self.resolution
        return x, y

    def in_bounds(self, cell):
        col, row = cell
        return 0 <= col < self.width and 0 <= row < self.height

    def value(self, cell):
        col, row = cell
        return self.data[row * self.width + col]

    def is_occupied(self, cell):
        return self.value(cell) >= self.occupied_threshold

    def is_unknown(self, cell):
        return self.value(cell) == self.UNKNOWN

    def is_traversable(self, cell):
        return self.in_bounds(cell) and not self.is_occupied(cell)

    def inflate(self, margin):
        radius = int(margin / self.resolution + 1e-9)
        offsets = [
            (delta_col, delta_row)
            for delta_col in range(-radius, radius + 1)
            for delta_row in range(-radius, radius + 1)
            if math.hypot(delta_col, delta_row) * self.resolution <= margin + 1e-9
        ]
        result = list(self.data)
        for index, value in enumerate(self.data):
            if value < self.occupied_threshold:
                continue
            row, col = divmod(index, self.width)
            for dc, dr in offsets:
                cell = (col + dc, row + dr)
                if self.in_bounds(cell):
                    result[cell[1] * self.width + cell[0]] = self.OCCUPIED
        return GridMap(result, self.width, self.height, self.resolution,
                       self.origin_x, self.origin_y, self.occupied_threshold)