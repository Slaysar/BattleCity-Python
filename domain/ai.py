from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

from domain.geometry import Direction

if TYPE_CHECKING:
    from domain.level import Level
    from domain.tank import Tank


@dataclass(frozen=True)
class TankAction:
    move_direction: Direction | None
    should_shoot: bool


class AIStrategy(ABC):
    @abstractmethod
    def decide(self, tank: Tank, level: Level, dt: float) -> TankAction:
        ...


class PatrolStrategy(AIStrategy):
    def __init__(self) -> None:
        self._dir_timer: float = 0.0
        self._shoot_timer: float = 0.8

    def decide(self, tank: Tank, level: Level, dt: float) -> TankAction:
        self._dir_timer -= dt
        self._shoot_timer -= dt

        direction = tank.direction
        if self._dir_timer <= 0:
            direction = random.choice(list(Direction))
            self._dir_timer = random.uniform(1.2, 3.0)

        should_shoot = self._shoot_timer <= 0
        if should_shoot:
            self._shoot_timer = random.uniform(0.6, 1.8)

        return TankAction(move_direction=direction, should_shoot=should_shoot)


class ChasePlayerStrategy(AIStrategy):
    def __init__(self) -> None:
        self._rethink_timer: float = 0.0

    def decide(self, tank: Tank, level: Level, dt: float) -> TankAction:
        self._rethink_timer -= dt
        player = level.get_player_tank()
        if player is None:
            return TankAction(move_direction=tank.direction, should_shoot=False)

        dx = player.rect.x - tank.rect.x
        dy = player.rect.y - tank.rect.y

        direction = tank.direction
        if self._rethink_timer <= 0:
            if abs(dx) > abs(dy):
                direction = Direction.RIGHT if dx > 0 else Direction.LEFT
            else:
                direction = Direction.DOWN if dy > 0 else Direction.UP
            self._rethink_timer = 0.4

        aligned = abs(dx) < tank.rect.width or abs(dy) < tank.rect.height
        return TankAction(move_direction=direction, should_shoot=aligned)


class RushBaseStrategy(AIStrategy):
    def __init__(self) -> None:
        self._rethink_timer: float = 0.0

    def decide(self, tank: Tank, level: Level, dt: float) -> TankAction:
        self._rethink_timer -= dt
        base = level.get_base_block()
        if base is None:
            return TankAction(move_direction=tank.direction, should_shoot=True)

        dx = base.rect.x - tank.rect.x
        dy = base.rect.y - tank.rect.y

        direction = tank.direction
        if self._rethink_timer <= 0:
            if abs(dx) > abs(dy):
                direction = Direction.RIGHT if dx > 0 else Direction.LEFT
            else:
                direction = Direction.DOWN if dy > 0 else Direction.UP
            self._rethink_timer = 0.5

        return TankAction(move_direction=direction, should_shoot=True)


ALL_STRATEGIES: tuple[type[AIStrategy], ...] = (
    PatrolStrategy,
    ChasePlayerStrategy,
    RushBaseStrategy,
)


def next_random_strategy(current: AIStrategy) -> AIStrategy:
    candidates = [cls for cls in ALL_STRATEGIES if not isinstance(current, cls)]
    return random.choice(candidates)()
