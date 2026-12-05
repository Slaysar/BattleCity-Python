from dataclasses import dataclass


@dataclass
class GameState:
    lives: int = 3
    scores: int = 0
    current_level_index: int = 0