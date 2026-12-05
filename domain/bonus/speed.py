from domain.bonus.bonus import Bonus
from domain.game_state import GameState
from domain.level import Level


class Speed(Bonus):
    MULTIPLIER: float = 1.6
    DURATION: float = 8.0

    def use_bonus(self, level: Level, game_state: GameState) -> None:
        player = level.get_player_tank()
        if player is not None:
            player.apply_speed_boost(self.MULTIPLIER, self.DURATION)