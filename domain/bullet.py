from __future__ import annotations

from dataclasses import dataclass

from domain.geometry import Direction, Rect
from domain.shot import AmmoSpec


@dataclass
class Bullet:
    rect: Rect
    direction: Direction
    spec: AmmoSpec
    is_enemy: bool
    is_alive: bool = True

    def move(self, dt: float) -> None:
        self.rect.x += self.direction.dx * self.spec.speed * dt
        self.rect.y += self.direction.dy * self.spec.speed * dt

    def destroy(self) -> None:
        self.is_alive = False