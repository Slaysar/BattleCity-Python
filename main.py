from pathlib import Path
import pygame

from application.game_engine import GameEngine, LevelStatus
from domain.game_state import GameState
from infrastructure.level_loader import load_level
from infrastructure.pygame_input import read_player_input
from infrastructure.pygame_renderer import PygameRenderer

LEVEL_FILES = [
    Path("levels/level_1.txt"),
    Path("levels/level_2.txt"),
    Path("levels/level_3.txt"),
    Path("levels/level_4.txt"),
]


def main() -> None:
    pygame.init()
    clock = pygame.time.Clock()

    game_state = GameState(lives=3, scores=0, current_level_index=0)
    level = load_level(LEVEL_FILES[0])
    engine = GameEngine(level, game_state)
    renderer = PygameRenderer(level.width, level.height)

    screen_state: str = "playing"  # "playing" | "level_won" | "game_over" | "victory"
    message: str | None = None
    running = True

    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if screen_state == "level_won" and event.key in (pygame.K_r, pygame.K_RETURN):
                    next_idx = game_state.current_level_index + 1
                    game_state.current_level_index = next_idx
                    level = load_level(LEVEL_FILES[next_idx])
                    engine = GameEngine(level, game_state)
                    screen_state = "playing"
                    message = None
                elif screen_state in ("game_over", "victory") and event.key == pygame.K_r:
                    game_state = GameState(lives=3, scores=0, current_level_index=0)
                    level = load_level(LEVEL_FILES[0])
                    engine = GameEngine(level, game_state)
                    screen_state = "playing"
                    message = None

        if screen_state == "playing":
            status = engine.update(dt, read_player_input())
            if status == LevelStatus.LOST:
                screen_state = "game_over"
                message = "GAME OVER\nPress R to restart"
            elif status == LevelStatus.WON:
                if game_state.current_level_index + 1 < len(LEVEL_FILES):
                    screen_state = "level_won"
                    message = "YOU WIN!\nPress R for next level"
                else:
                    screen_state = "victory"
                    message = "VICTORY! ALL LEVELS CLEARED\nPress R to restart"

        renderer.draw(level, game_state, len(LEVEL_FILES), message)

    pygame.quit()


if __name__ == "__main__":
    main()