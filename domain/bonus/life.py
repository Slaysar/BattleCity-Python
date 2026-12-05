from domain.bonus.bonus import Bonus
from domain.game_state import GameState
from domain.level import Level


class Life(Bonus):
    BONUS_LIFE: int = 1

    def use_bonus(self, level: Level, game_state: GameState) -> None:
        game_state.lives += self.BONUS_LIFE