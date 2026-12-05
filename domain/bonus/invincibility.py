from domain.bonus.bonus import Bonus
from domain.game_state import GameState
from domain.level import Level


class Invincibility(Bonus):
    DURATION: float = 5.0

    def use_bonus(self, level: Level, game_state: GameState) -> None:
        player = level.get_player_tank()
        if player is not None:
            player.apply_invincibility(self.DURATION)