from __future__ import annotations

from typing import TYPE_CHECKING

from domain.block import Block, BlockType
from domain.bullet import Bullet
from domain.geometry import Rect
from domain.tank import Tank

if TYPE_CHECKING:
    from domain.bonus.bonus import Bonus


class Level:
    def __init__(
        self,
        width: int,
        height: int,
        blocks: list[Block],
        tanks: list[Tank],
    ) -> None:
        self.width = width
        self.height = height
        self.blocks = blocks
        self.tanks = tanks
        self.bullets: list[Bullet] = []
        self.bonuses: list[Bonus] = []

    def get_player_tank(self) -> Tank | None:
        for tank in self.tanks:
            if not tank.is_enemy and tank.is_alive:
                return tank
        return None

    def get_base_block(self) -> Block | None:
        for block in self.blocks:
            if block.block_type == BlockType.BASE and not block.is_destroyed:
                return block
        return None

    def is_inside(self, rect: Rect) -> bool:
        return (
            rect.left >= 0
            and rect.right <= self.width
            and rect.top >= 0
            and rect.bottom <= self.height
        )