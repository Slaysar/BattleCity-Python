import pytest

from application.game_engine import GameEngine, LevelStatus, PlayerInput
from domain.block import Block, BlockType
from domain.bonus.bomb import Bomb
from domain.bonus.life import Life
from domain.bonus.score import Score
from domain.bonus.speed import Speed
from domain.game_state import GameState
from domain.geometry import Direction, Rect
from domain.level import Level
from domain.tank import Tank, TankType


@pytest.fixture
def make_engine():
    def _factory(
        blocks: list[Block] | None = None,
        tanks: list[Tank] | None = None,
        lives: int = 3,
    ) -> tuple[GameEngine, Level, GameState]:
        level = Level(
            width=400,
            height=400,
            blocks=blocks or [],
            tanks=tanks or [],
        )
        state = GameState(lives=lives)
        return GameEngine(level, state), level, state

    return _factory


def test_tank_cannot_move_through_brick_or_water(make_engine) -> None:
    player = Tank.create(TankType.PLAYER, Rect(100, 100, 32, 32))
    brick = Block.create(BlockType.BRICK, Rect(100, 68, 32, 32))
    water = Block.create(BlockType.WATER, Rect(132, 100, 32, 32))
    engine, _, _ = make_engine(blocks=[brick, water], tanks=[player])

    engine.update(0.1, PlayerInput(move_direction=Direction.UP))
    assert player.rect.y == 100

    engine.update(0.1, PlayerInput(move_direction=Direction.RIGHT))
    assert player.rect.x == 100


def test_bullet_flies_over_water_and_breaks_brick(make_engine) -> None:
    player = Tank.create(TankType.PLAYER, Rect(100, 200, 32, 32), Direction.UP)
    water = Block.create(BlockType.WATER, Rect(100, 150, 32, 32))
    brick = Block.create(BlockType.BRICK, Rect(100, 100, 32, 32))
    engine, level, _ = make_engine(blocks=[water, brick], tanks=[player])

    engine.update(0.01, PlayerInput(shoot=True))
    for _ in range(20):
        engine.update(0.05, PlayerInput())

    assert water in level.blocks
    assert brick not in level.blocks


def test_concrete_blocks_normal_shot_but_breaks_on_heavy_shot(make_engine) -> None:
    concrete = Block.create(BlockType.CONCRETE, Rect(100, 100, 32, 32))
    normal_tank = Tank.create(TankType.FAST, Rect(100, 200, 32, 32), Direction.UP)
    heavy_tank = Tank.create(TankType.ARMORED, Rect(100, 200, 32, 32), Direction.UP)

    engine1, level1, _ = make_engine(blocks=[concrete], tanks=[normal_tank])
    bullet1 = normal_tank.shoot()
    assert bullet1 is not None
    level1.bullets.append(bullet1)
    for _ in range(15):
        engine1.update(0.05, PlayerInput())
    assert concrete.health == 3

    engine2, level2, _ = make_engine(blocks=[concrete], tanks=[heavy_tank])
    bullet2 = heavy_tank.shoot()
    assert bullet2 is not None
    level2.bullets.append(bullet2)
    for _ in range(15):
        engine2.update(0.05, PlayerInput())
    assert concrete.health == 1


def test_incendiary_shot_burns_forest(make_engine) -> None:
    forest = Block.create(BlockType.FOREST, Rect(100, 100, 32, 32))
    rapid_tank = Tank.create(TankType.RAPID_FIRE, Rect(100, 200, 32, 32), Direction.UP)
    engine, level, _ = make_engine(blocks=[forest], tanks=[rapid_tank])

    bullet = rapid_tank.shoot()
    assert bullet is not None
    level.bullets.append(bullet)
    for _ in range(15):
        engine.update(0.05, PlayerInput())

    assert forest not in level.blocks


def test_destroying_base_loses_level(make_engine) -> None:
    base = Block.create(BlockType.BASE, Rect(100, 100, 32, 32))
    enemy = Tank.create(TankType.SIMPLE, Rect(100, 200, 32, 32), Direction.UP)
    engine, level, _ = make_engine(blocks=[base], tanks=[enemy])

    bullet = enemy.shoot()
    assert bullet is not None
    level.bullets.append(bullet)

    status = LevelStatus.PLAYING
    for _ in range(15):
        status = engine.update(0.05, PlayerInput())

    assert status == LevelStatus.LOST


def test_bonuses_apply_effects_and_bomb_wins_level(make_engine) -> None:
    player = Tank.create(TankType.PLAYER, Rect(100, 100, 32, 32))
    enemy = Tank.create(TankType.SIMPLE, Rect(300, 300, 32, 32))
    base = Block.create(BlockType.BASE, Rect(200, 360, 32, 32))
    engine, level, state = make_engine(blocks=[base], tanks=[player, enemy])

    Life(Rect(0, 0, 28, 28)).use_bonus(level, state)
    Score(Rect(0, 0, 28, 28)).use_bonus(level, state)
    Speed(Rect(0, 0, 28, 28)).use_bonus(level, state)

    assert state.lives == 4
    assert state.scores == 500
    assert player.current_speed > player.base_speed

    Bomb(Rect(0, 0, 28, 28)).use_bonus(level, state)
    status = engine.update(0.01, PlayerInput())
    assert status == LevelStatus.WON
    assert state.scores == 600