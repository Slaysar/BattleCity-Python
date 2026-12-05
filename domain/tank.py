from __future__ import annotations
import random

from dataclasses import dataclass
from enum import Enum

from domain.ai import AIStrategy, next_random_strategy
from domain.bullet import Bullet
from domain.geometry import Direction, Rect
from domain.shot import AMMO_PRESETS, AmmoSpec, AmmoType


class TankType(Enum):
    PLAYER = "player"
    SIMPLE = "simple"
    RAPID_FIRE = "rapid_fire"
    FAST = "fast"
    ARMORED = "armored"


@dataclass(frozen=True)
class TankStats:
    max_health: int
    speed: float
    reload_time: float
    ammo: AmmoSpec
    score_value: int


TANK_PRESETS = {
    TankType.PLAYER: TankStats(
        max_health=3,
        speed=140.0,
        reload_time=0.45,
        ammo=AMMO_PRESETS[AmmoType.NORMAL],
        score_value=0,
    ),
    TankType.SIMPLE: TankStats(
        max_health=1,
        speed=110.0,
        reload_time=1.0,
        ammo=AMMO_PRESETS[AmmoType.WEAK],
        score_value=100,
    ),
    TankType.RAPID_FIRE: TankStats(
        max_health=2,
        speed=115.0,
        reload_time=0.35,
        ammo=AMMO_PRESETS[AmmoType.INCENDIARY],
        score_value=200,
    ),
    TankType.FAST: TankStats(
        max_health=1,
        speed=185.0,
        reload_time=0.8,
        ammo=AMMO_PRESETS[AmmoType.NORMAL],
        score_value=200,
    ),
    TankType.ARMORED: TankStats(
        max_health=4,
        speed=80.0,
        reload_time=1.1,
        ammo=AMMO_PRESETS[AmmoType.CONCRETE_PIERCING],
        score_value=400,
    ),
}


class Tank:
    BULLET_SIZE = 8.0

    def __init__(
        self,
        tank_type: TankType,
        rect: Rect,
        direction: Direction,
        stats: TankStats,
        is_enemy: bool,
        ai_strategy: AIStrategy | None = None,
    ) -> None:
        self.tank_type = tank_type
        self.rect = rect
        self.direction = direction
        self.health = stats.max_health
        self.base_speed = stats.speed
        self.ammo = stats.ammo
        self.reload_time = stats.reload_time
        self.score_value = stats.score_value
        self.is_enemy = is_enemy
        self.ai_strategy = ai_strategy
        self.tactic_timer: float = random.uniform(5.0, 8.0)

        self.reload_timer: float = 0.0
        self.speed_boost_timer: float = 0.0
        self.speed_multiplier: float = 1.0

        self.is_invincibility: bool = False
        self.invincibility_timer: float = 0.0

    @classmethod
    def create(
        cls,
        tank_type: TankType,
        rect: Rect,
        direction: Direction = Direction.UP,
        ai_strategy: AIStrategy | None = None,
    ) -> Tank:
        return cls(
            tank_type=tank_type,
            rect=rect,
            direction=direction,
            stats=TANK_PRESETS[tank_type],
            is_enemy=tank_type != TankType.PLAYER,
            ai_strategy=ai_strategy,
        )

    @property
    def current_speed(self) -> float:
        if self.speed_boost_timer > 0:
            return self.base_speed * self.speed_multiplier
        return self.base_speed

    @property
    def is_alive(self) -> bool:
        return self.health > 0

    @property
    def can_shoot(self) -> bool:
        return self.reload_timer <= 0

    def next_rect(self, direction: Direction, dt: float) -> Rect:
        distance = self.current_speed * dt
        return self.rect.moved(direction.dx * distance, direction.dy * distance)

    def move(self, direction: Direction, dt: float) -> None:
        self.direction = direction
        self.rect = self.next_rect(direction, dt)

    def update(self, dt: float) -> None:
        if self.reload_timer > 0:
            self.reload_timer = max(0.0, self.reload_timer - dt)

        if self.speed_boost_timer > 0:
            self.speed_boost_timer = max(0.0, self.speed_boost_timer - dt)

        if self.invincibility_timer > 0:
            self.invincibility_timer = max(0.0, self.invincibility_timer - dt)
        else:
            self.is_invincibility = False

        if self.is_enemy and self.ai_strategy is not None:
            self.tactic_timer -= dt
            if self.tactic_timer <= 0:
                self.ai_strategy = next_random_strategy(self.ai_strategy)
                self.tactic_timer = random.uniform(5.0, 8.0)

    def apply_invincibility(self, duration: float):
        self.is_invincibility = True
        self.invincibility_timer = duration

    def apply_speed_boost(self, multiplier: float, duration: float) -> None:
        self.speed_multiplier = multiplier
        self.speed_boost_timer = duration

    def take_damage(self, damage: int) -> None:
        if self.is_invincibility:
            return
        self.health = max(0, self.health - damage)

    def shoot(self) -> Bullet | None:
        if not self.can_shoot:
            return None

        self.reload_timer = self.reload_time
        half = self.BULLET_SIZE / 2
        cx = self.rect.x + self.rect.width / 2
        cy = self.rect.y + self.rect.height / 2

        if self.direction == Direction.UP:
            bx, by = cx - half, self.rect.top - self.BULLET_SIZE
        elif self.direction == Direction.DOWN:
            bx, by = cx - half, self.rect.bottom
        elif self.direction == Direction.LEFT:
            bx, by = self.rect.left - self.BULLET_SIZE, cy - half
        else:
            bx, by = self.rect.right, cy - half

        return Bullet(
            rect=Rect(bx, by, self.BULLET_SIZE, self.BULLET_SIZE),
            direction=self.direction,
            spec=self.ammo,
            is_enemy=self.is_enemy,
        )