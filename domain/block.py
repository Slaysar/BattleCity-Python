from dataclasses import dataclass
from enum import Enum

from domain.geometry import Rect


class BlockType(Enum):
    BRICK = "brick"
    CONCRETE = "concrete"
    WATER = "water"
    BUSH = "bush"
    FOREST = "forest"
    BASE = "base"


DEFAULT_BLOCK_HEALTH = {
    BlockType.BRICK: 2,
    BlockType.CONCRETE: 3,
    BlockType.FOREST: 1,
    BlockType.BASE: 1,
    BlockType.WATER: 1,
    BlockType.BUSH: 1,
}


@dataclass
class Block:
    block_type: BlockType
    rect: Rect
    health: int

    @classmethod
    def create(cls, block_type: BlockType, rect: Rect) -> "Block":
        return cls(
            block_type=block_type,
            rect=rect,
            health=DEFAULT_BLOCK_HEALTH[block_type],
        )

    @property
    def blocks_tank(self) -> bool:
        return self.block_type in {
            BlockType.BRICK,
            BlockType.CONCRETE,
            BlockType.WATER,
            BlockType.BASE,
        }

    @property
    def blocks_bullet(self) -> bool:
        return self.block_type in {
            BlockType.BRICK,
            BlockType.CONCRETE,
            BlockType.BASE,
        }

    @property
    def is_destructible(self) -> bool:
        return self.block_type in {
            BlockType.BRICK,
            BlockType.CONCRETE,
            BlockType.FOREST,
            BlockType.BASE,
        }

    @property
    def requires_heavy_shot(self) -> bool:
        return self.block_type == BlockType.CONCRETE

    @property
    def is_burnable(self) -> bool:
        return self.block_type == BlockType.FOREST

    @property
    def is_overlay(self) -> bool:
        return self.block_type in {BlockType.BUSH, BlockType.FOREST}

    @property
    def is_destroyed(self) -> bool:
        return self.is_destructible and self.health <= 0