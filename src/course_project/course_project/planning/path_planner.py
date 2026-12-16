from abc import ABC, abstractmethod

class PlanResult:
    def __init__(self, path, expanded):
        self.path = path
        self.expanded = expanded

    def __repr__(self):
        return f"PlanResult(path={self.path!r}, expanded={self.expanded!r})"

    @property
    def found(self):
        return bool(self.path)


class PathPlanner(ABC):
    @abstractmethod
    def plan(self, grid, start, goal):
        """return PlanResult for cells start and goal of inflated grid"""