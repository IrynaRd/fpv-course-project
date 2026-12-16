from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..mission_manager_node import MissionManagerNode

class FlightStateHandler(ABC):
    @abstractmethod
    def handle(self, node: "MissionManagerNode") -> None:
        pass