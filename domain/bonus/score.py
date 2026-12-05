from domain.bonus.bonus import Bonus
from domain.game_state import GameState
from domain.level import Level


class Score(Bonus):
    SCORE_BONUS: int = 500

    def use_bonus(self, level: Level, game_state: GameState) -> None:
        game_state.scores += self.SCORE_BONUS