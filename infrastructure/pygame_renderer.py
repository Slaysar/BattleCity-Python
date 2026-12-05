import math
import pygame

from domain.block import Block, BlockType
from domain.bonus.bomb import Bomb
from domain.bonus.bonus import Bonus
from domain.bonus.invincibility import Invincibility
from domain.bonus.life import Life
from domain.bonus.score import Score
from domain.bonus.speed import Speed
from domain.bullet import Bullet
from domain.game_state import GameState
from domain.geometry import Direction
from domain.level import Level
from domain.tank import Tank, TankType


TANK_PALETTES = {
    TankType.PLAYER: ((230, 190, 45), (170, 135, 25)),
    TankType.SIMPLE: ((185, 190, 195), (125, 130, 135)),
    TankType.RAPID_FIRE: ((215, 75, 75), (150, 45, 45)),
    TankType.FAST: ((65, 200, 195), (35, 140, 135)),
    TankType.ARMORED: ((155, 95, 220), (105, 55, 160)),
}


class PygameRenderer:
    HUD_HEIGHT = 44

    def __init__(self, width: int, height: int) -> None:
        self.screen = pygame.display.set_mode((width, height + self.HUD_HEIGHT))
        pygame.display.set_caption("Battle City")
        self.font = pygame.font.SysFont("consolas", 18, bold=True)
        self.big_font = pygame.font.SysFont("consolas", 34, bold=True)

    def draw(
        self,
        level: Level,
        game_state: GameState,
        total_levels: int,
        message: str | None = None,
    ) -> None:
        ticks = pygame.time.get_ticks()
        self._draw_background(level.width, level.height)

        # Слой 1: стены, вода, база
        for block in level.blocks:
            if not block.is_overlay:
                self._draw_block(block, ticks)

        # Слой 2: бонусы, танки, пули
        for bonus in level.bonuses:
            self._draw_bonus(bonus, ticks)

        for tank in level.tanks:
            if tank.is_alive:
                self._draw_tank(tank)

        for bullet in level.bullets:
            if bullet.is_alive:
                self._draw_bullet(bullet)

        # Слой 3: кусты и лес поверх танков
        for block in level.blocks:
            if block.is_overlay:
                self._draw_overlay(block)

        self._draw_hud(level, game_state, total_levels)

        if message is not None:
            self._draw_message(level, message)

        pygame.display.flip()

    def _draw_background(self, width: int, height: int) -> None:
        self.screen.fill((22, 24, 30))
        for x in range(0, width, 48):
            pygame.draw.line(self.screen, (30, 33, 41), (x, 0), (x, height))
        for y in range(0, height, 48):
            pygame.draw.line(self.screen, (30, 33, 41), (0, y), (width, y))

    def _draw_block(self, block: Block, ticks: int) -> None:
        x, y = int(block.rect.x), int(block.rect.y)
        w, h = int(block.rect.width), int(block.rect.height)
        r = pygame.Rect(x, y, w, h)

        if block.block_type == BlockType.BRICK:
            pygame.draw.rect(self.screen, (165, 68, 42), r)
            mortar = (95, 40, 26)
            for row in range(4):
                ry = y + row * (h // 4)
                pygame.draw.line(self.screen, mortar, (x, ry), (x + w, ry), 2)
                offset = 0 if row % 2 == 0 else w // 4
                for col in range(2):
                    cx = x + (col * (w // 2) + offset) % w
                    pygame.draw.line(self.screen, mortar, (cx, ry), (cx, ry + h // 4), 2)
            if block.health == 1:
                pygame.draw.line(self.screen, (35, 25, 25), (x + 6, y + 6), (x + w - 8, y + h - 8), 3)

        elif block.block_type == BlockType.CONCRETE:
            pygame.draw.rect(self.screen, (140, 146, 158), r)
            pygame.draw.line(self.screen, (195, 200, 210), (x, y), (x + w - 1, y), 3)
            pygame.draw.line(self.screen, (195, 200, 210), (x, y), (x, y + h - 1), 3)
            pygame.draw.line(self.screen, (85, 90, 100), (x, y + h - 2), (x + w - 1, y + h - 2), 3)
            pygame.draw.line(self.screen, (85, 90, 100), (x + w - 2, y), (x + w - 2, y + h - 1), 3)
            pygame.draw.rect(self.screen, (110, 116, 126), (x + 10, y + 10, w - 20, h - 20), 2)

        elif block.block_type == BlockType.WATER:
            pygame.draw.rect(self.screen, (34, 98, 190), r)
            shift = (ticks // 180) % 12
            for wy in range(y + 8, y + h, 14):
                pygame.draw.arc(
                    self.screen,
                    (115, 185, 255),
                    (x + shift - 6, wy, 20, 8),
                    0,
                    math.pi,
                    2,
                )
                pygame.draw.arc(
                    self.screen,
                    (115, 185, 255),
                    (x + shift + 18, wy, 20, 8),
                    0,
                    math.pi,
                    2,
                )

        elif block.block_type == BlockType.BASE:
            pygame.draw.rect(self.screen, (45, 45, 55), r)
            cx, cy = r.center
            shield = [(cx, y + 6), (x + w - 8, y + 14), (x + w - 12, y + h - 8), (cx, y + h - 4), (x + 12, y + h - 8), (x + 8, y + 14)]
            pygame.draw.polygon(self.screen, (235, 185, 40), shield)
            pygame.draw.polygon(self.screen, (255, 235, 130), shield, 2)
            pygame.draw.circle(self.screen, (190, 50, 40), (cx, cy), 6)

    def _draw_overlay(self, block: Block) -> None:
        w, h = int(block.rect.width), int(block.rect.height)
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        if block.block_type == BlockType.BUSH:
            circles = [(14, 14, 13), (34, 14, 13), (14, 34, 13), (34, 34, 13), (24, 24, 15)]
            for cx, cy, rad in circles:
                pygame.draw.circle(surf, (55, 175, 70, 175), (cx, cy), rad)
        else:  # FOREST
            circles = [(14, 16, 15), (34, 16, 15), (24, 32, 16), (24, 20, 17)]
            for cx, cy, rad in circles:
                pygame.draw.circle(surf, (22, 105, 40, 205), (cx, cy), rad)
            pygame.draw.circle(surf, (40, 135, 55, 190), (24, 22), 10)
        self.screen.blit(surf, (block.rect.x, block.rect.y))

    def _draw_tank(self, tank: Tank) -> None:
        x, y = int(tank.rect.x), int(tank.rect.y)
        w, h = int(tank.rect.width), int(tank.rect.height)
        body_color, track_color = TANK_PALETTES[tank.tank_type]

        if tank.speed_boost_timer > 0:
            pygame.draw.rect(self.screen, (70, 200, 255), (x - 3, y - 3, w + 6, h + 6), 2, border_radius=6)

        if tank.invincibility_timer > 0:
            pygame.draw.rect(self.screen, (230, 230, 230), (x - 3, y - 3, w + 6, h + 6), 2, border_radius=6)

        # Гусеницы по бокам в зависимости от направления
        if tank.direction in (Direction.UP, Direction.DOWN):
            pygame.draw.rect(self.screen, track_color, (x, y + 2, 8, h - 4), border_radius=2)
            pygame.draw.rect(self.screen, track_color, (x + w - 8, y + 2, 8, h - 4), border_radius=2)
            pygame.draw.rect(self.screen, body_color, (x + 6, y + 4, w - 12, h - 8), border_radius=4)
        else:
            pygame.draw.rect(self.screen, track_color, (x + 2, y, w - 4, 8), border_radius=2)
            pygame.draw.rect(self.screen, track_color, (x + 2, y + h - 8, w - 4, 8), border_radius=2)
            pygame.draw.rect(self.screen, body_color, (x + 4, y + 6, w - 8, h - 12), border_radius=4)

        cx, cy = x + w // 2, y + h // 2
        pygame.draw.circle(self.screen, track_color, (cx, cy), 10)
        pygame.draw.circle(self.screen, body_color, (cx, cy), 8)
        end_x = cx + tank.direction.dx * (w // 2 + 4)
        end_y = cy + tank.direction.dy * (h // 2 + 4)
        pygame.draw.line(self.screen, (235, 235, 240), (cx, cy), (end_x, end_y), 5)

        for i in range(tank.health):
            pygame.draw.rect(self.screen, (90, 230, 110), (x + 2 + i * 9, y - 6, 7, 3))

    def _draw_bullet(self, bullet: Bullet) -> None:
        cx = int(bullet.rect.x + bullet.rect.width / 2)
        cy = int(bullet.rect.y + bullet.rect.height / 2)
        if bullet.spec.is_incendiary:
            pygame.draw.circle(self.screen, (255, 90, 30), (cx, cy), 6)
            pygame.draw.circle(self.screen, (255, 220, 90), (cx, cy), 3)
        elif bullet.spec.can_break_concrete:
            pygame.draw.circle(self.screen, (180, 220, 255), (cx, cy), 5)
            pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 2)
        else:
            pygame.draw.circle(self.screen, (255, 235, 110), (cx, cy), 4)

    def _draw_bonus(self, bonus: Bonus, ticks: int) -> None:
        pulse = 1 if (ticks // 250) % 2 == 0 else 0
        r = pygame.Rect(
            int(bonus.rect.x) - pulse,
            int(bonus.rect.y) - pulse,
            int(bonus.rect.width) + pulse * 2,
            int(bonus.rect.height) + pulse * 2,
        )
        color, label = self._bonus_style(bonus)
        pygame.draw.rect(self.screen, color, r, border_radius=6)
        pygame.draw.rect(self.screen, (255, 255, 255), r, 2, border_radius=6)
        text = self.font.render(label, True, (15, 15, 20))
        self.screen.blit(text, text.get_rect(center=r.center))

    def _draw_hud(self, level: Level, game_state: GameState, total_levels: int) -> None:
        hud_rect = pygame.Rect(0, level.height, level.width, self.HUD_HEIGHT)
        pygame.draw.rect(self.screen, (32, 34, 42), hud_rect)
        pygame.draw.line(self.screen, (65, 70, 85), (0, level.height), (level.width, level.height), 2)
        hud_text = (
            f"LVL {game_state.current_level_index + 1}/{total_levels}   "
            f"LIVES: {game_state.lives}   SCORE: {game_state.scores}"
        )
        self.screen.blit(self.font.render(hud_text, True, (235, 235, 240)), (16, level.height + 12))

    def _draw_message(self, level: Level, message: str) -> None:
        overlay = pygame.Surface((level.width, level.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        self.screen.blit(overlay, (0, 0))

        lines = message.splitlines()
        total_h = len(lines) * 44
        start_y = level.height // 2 - total_h // 2 + 22
        for i, line in enumerate(lines):
            font = self.big_font if i == 0 else self.font
            color = (255, 230, 80) if i == 0 else (225, 225, 235)
            surf = font.render(line, True, color)
            self.screen.blit(surf, surf.get_rect(center=(level.width // 2, start_y + i * 44)))

    @staticmethod
    def _bonus_style(bonus: object) -> tuple[tuple[int, int, int], str]:
        if isinstance(bonus, Bomb):
            return (225, 75, 75), "B"
        if isinstance(bonus, Life):
            return (80, 215, 110), "+"
        if isinstance(bonus, Score):
            return (245, 205, 65), "$"
        if isinstance(bonus, Speed):
            return (70, 185, 245), "S"
        if isinstance(bonus, Invincibility):
            return (230, 230, 230), "I"

        return (200, 200, 200), "?"