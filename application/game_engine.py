from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum

from domain.bonus.bomb import Bomb
from domain.bonus.bonus import Bonus
from domain.bonus.invincibility import Invincibility
from domain.bonus.life import Life
from domain.bonus.score import Score
from domain.bonus.speed import Speed
from domain.game_state import GameState
from domain.geometry import Direction, Rect
from domain.level import Level
from domain.tank import Tank, TankType


class LevelStatus(Enum):
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class PlayerInput:
    move_direction: Direction | None = None
    shoot: bool = False


class GameEngine:
    BONUS_CLASSES: tuple[type[Bonus], ...] = (Invincibility, Bomb, Life, Score, Speed)

    def __init__(self, level: Level, game_state: GameState) -> None:
        self.level = level
        self.game_state = game_state
        player = level.get_player_tank()
        self._player_spawn = (
            Rect(player.rect.x, player.rect.y, player.rect.width, player.rect.height)
            if player is not None
            else Rect(0, 0, 32, 32)
        )

    def update(self, dt: float, player_input: PlayerInput) -> LevelStatus:
        for tank in self.level.tanks:
            if tank.is_alive:
                tank.update(dt)

        self._handle_player(dt, player_input)
        self._handle_enemies(dt)
        self._update_bullets(dt)
        self._cleanup_destroyed()
        self._update_bonuses(dt)

        return self._check_status()

    def _handle_player(self, dt: float, player_input: PlayerInput) -> None:
        player = self.level.get_player_tank()
        if player is None:
            return

        if player_input.move_direction is not None:
            self._try_move_tank(player, player_input.move_direction, dt)

        if player_input.shoot:
            bullet = player.shoot()
            if bullet is not None:
                self.level.bullets.append(bullet)

    def _handle_enemies(self, dt: float) -> None:
        for tank in self.level.tanks:
            if not tank.is_enemy or not tank.is_alive or tank.ai_strategy is None:
                continue

            action = tank.ai_strategy.decide(tank, self.level, dt)
            if action.move_direction is not None:
                self._try_move_tank(tank, action.move_direction, dt)

            if action.should_shoot:
                bullet = tank.shoot()
                if bullet is not None:
                    self.level.bullets.append(bullet)

    def _try_move_tank(self, tank: Tank, direction: Direction, dt: float) -> None:
        tank.direction = direction
        candidate = tank.next_rect(direction, dt)

        if not self.level.is_inside(candidate):
            return

        for block in self.level.blocks:
            if block.blocks_tank and candidate.intersects(block.rect):
                return

        for other in self.level.tanks:
            if other is not tank and other.is_alive and candidate.intersects(other.rect):
                return

        tank.move(direction, dt)

    def _update_bullets(self, dt: float) -> None:
        for bullet in self.level.bullets:
            if not bullet.is_alive:
                continue

            bullet.move(dt)
            if not self.level.is_inside(bullet.rect):
                bullet.destroy()
                continue

            for block in self.level.blocks:
                if block.is_destroyed or not bullet.rect.intersects(block.rect):
                    continue

                if block.is_burnable and bullet.spec.is_incendiary:
                    block.health = 0
                    bullet.destroy()
                    break

                if block.blocks_bullet:
                    if block.requires_heavy_shot and not bullet.spec.can_break_concrete:
                        bullet.destroy()
                    elif block.is_destructible:
                        block.health -= bullet.spec.damage
                        bullet.destroy()
                    else:
                        bullet.destroy()
                    break

            if not bullet.is_alive:
                continue

            for tank in self.level.tanks:
                if not tank.is_alive or tank.is_enemy == bullet.is_enemy:
                    continue
                if bullet.rect.intersects(tank.rect):
                    tank.take_damage(bullet.spec.damage)
                    bullet.destroy()
                    if not tank.is_alive:
                        self._on_tank_destroyed(tank)
                    break

    def _on_tank_destroyed(self, tank: Tank) -> None:
        if tank.is_enemy:
            self.game_state.scores += tank.score_value
            if random.random() < 0.35:
                bonus_cls = random.choice(self.BONUS_CLASSES)
                bonus_rect = Rect(tank.rect.x, tank.rect.y, 28, 28)
                self.level.bonuses.append(bonus_cls(bonus_rect))
        else:
            self.game_state.lives -= 1
            if self.game_state.lives > 0:
                spawn_rect = Rect(
                    self._player_spawn.x,
                    self._player_spawn.y,
                    self._player_spawn.width,
                    self._player_spawn.height,
                )
                self.level.tanks.append(Tank.create(TankType.PLAYER, spawn_rect))

    def _cleanup_destroyed(self) -> None:
        self.level.blocks = [b for b in self.level.blocks if not b.is_destroyed]
        self.level.bullets = [b for b in self.level.bullets if b.is_alive]
        self.level.tanks = [t for t in self.level.tanks if t.is_alive]

    def _update_bonuses(self, dt: float) -> None:
        player = self.level.get_player_tank()
        remaining: list[Bonus] = []

        for bonus in self.level.bonuses:
            bonus.lifetime -= dt
            if bonus.lifetime <= 0:
                continue
            if player is not None and player.rect.intersects(bonus.rect):
                bonus.use_bonus(self.level, self.game_state)
                continue
            remaining.append(bonus)

        self.level.bonuses = remaining

    def _check_status(self) -> LevelStatus:
        if self.level.get_base_block() is None:
            return LevelStatus.LOST
        if self.game_state.lives <= 0 and self.level.get_player_tank() is None:
            return LevelStatus.LOST
        if not any(tank.is_enemy for tank in self.level.tanks):
            return LevelStatus.WON
        return LevelStatus.PLAYING