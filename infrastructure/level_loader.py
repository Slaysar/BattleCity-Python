from pathlib import Path

from domain.ai import ChasePlayerStrategy, PatrolStrategy, RushBaseStrategy
from domain.block import Block, BlockType
from domain.geometry import Direction, Rect
from domain.level import Level
from domain.tank import Tank, TankType

TILE_SIZE = 48
TANK_SIZE = 36

BLOCK_SYMBOLS = {
    "#": BlockType.BRICK,
    "@": BlockType.CONCRETE,
    "~": BlockType.WATER,
    "*": BlockType.BUSH,
    "%": BlockType.FOREST,
    "B": BlockType.BASE,
}

ENEMY_SYMBOLS = {
    "1": (TankType.SIMPLE, PatrolStrategy),
    "2": (TankType.RAPID_FIRE, ChasePlayerStrategy),
    "3": (TankType.FAST, PatrolStrategy),
    "4": (TankType.ARMORED, RushBaseStrategy),
}


def load_level(path: str | Path) -> Level:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    cols = max((len(line) for line in lines), default=0)

    blocks: list[Block] = []
    tanks: list[Tank] = []
    offset = (TILE_SIZE - TANK_SIZE) / 2

    for row, line in enumerate(lines):
        for col, ch in enumerate(line):
            x = col * TILE_SIZE
            y = row * TILE_SIZE

            if ch in BLOCK_SYMBOLS:
                blocks.append(
                    Block.create(BLOCK_SYMBOLS[ch], Rect(x, y, TILE_SIZE, TILE_SIZE))
                )
            elif ch == "P":
                tanks.append(
                    Tank.create(
                        TankType.PLAYER,
                        Rect(x + offset, y + offset, TANK_SIZE, TANK_SIZE),
                        Direction.UP,
                    )
                )
            elif ch in ENEMY_SYMBOLS:
                tank_type, strategy_cls = ENEMY_SYMBOLS[ch]
                tanks.append(
                    Tank.create(
                        tank_type,
                        Rect(x + offset, y + offset, TANK_SIZE, TANK_SIZE),
                        Direction.DOWN,
                        strategy_cls(),
                    )
                )

    return Level(
        width=cols * TILE_SIZE,
        height=len(lines) * TILE_SIZE,
        blocks=blocks,
        tanks=tanks,
    )