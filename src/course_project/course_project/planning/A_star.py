import heapq
from .path_planner import PathPlanner, PlanResult

class AStarPlanner(PathPlanner):
    NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def __init__(self, weight=1.0, unknown_cost=3.0):
        if weight < 1.0 or unknown_cost < 1.0:
            raise ValueError('weight and unknown_cost must be >= 1')
        self.weight = weight
        self.unknown_cost = unknown_cost

    def plan(self, grid, start, goal):
        if not (grid.is_traversable(start) and grid.is_traversable(goal)):
            return PlanResult([], 0)

        queue = [(self._estimate(start, goal), 0.0, start)]
        cost = {start: 0.0}
        parent = {start: None}
        closed = set()

        while queue:
            _, _, cell = heapq.heappop(queue)
            if cell in closed:
                continue
            closed.add(cell)
            if cell == goal:
                return PlanResult(self._restore(parent, goal), len(closed))

            for dc, dr in self.NEIGHBORS:
                neighbor = (cell[0] + dc, cell[1] + dr)
                if neighbor in closed or not grid.is_traversable(neighbor):
                    continue
                step = self.unknown_cost if grid.is_unknown(neighbor) else 1.0
                new_cost = cost[cell] + step
                if new_cost < cost.get(neighbor, float('inf')):
                    cost[neighbor] = new_cost
                    parent[neighbor] = cell
                    estimate = self._estimate(neighbor, goal)
                    heapq.heappush(
                        queue, (new_cost + estimate, estimate, neighbor))
        return PlanResult([], len(closed))

    def _estimate(self, cell, goal):
        return self.weight * (abs(cell[0] - goal[0]) + abs(cell[1] - goal[1]))

    @staticmethod
    def _restore(parent, cell):
        path = []
        while cell is not None:
            path.append(cell)
            cell = parent[cell]
        return path[::-1]