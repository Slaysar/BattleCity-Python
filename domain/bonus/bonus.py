from __future__ import annotations

from abc import ABC, abstractmethod

from domain.game_state import GameState
from domain.geometry import Rect
from domain.level import Level


class Bonus(ABC):
    def __init__(self, rect: Rect, lifetime: float = 10.0) -> None:
        self.rect = rect
        self.lifetime = lifetime

    @abstractmethod
    def use_bonus(self, level: Level, game_state: GameState) -> None:
        ...