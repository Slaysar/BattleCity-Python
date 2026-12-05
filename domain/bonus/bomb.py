from domain.bonus.bonus import Bonus
from domain.game_state import GameState
from domain.level import Level


class Bomb(Bonus):
    def use_bonus(self, level: Level, game_state: GameState) -> None:
        for tank in level.tanks:
            if tank.is_enemy and tank.is_alive:
                game_state.scores += tank.score_value
                tank.health = 0