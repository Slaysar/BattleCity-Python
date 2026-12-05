import pygame

from application.game_engine import PlayerInput
from domain.geometry import Direction


def read_player_input() -> PlayerInput:
    keys = pygame.key.get_pressed()

    direction: Direction | None = None
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        direction = Direction.UP
    elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
        direction = Direction.DOWN
    elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
        direction = Direction.LEFT
    elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        direction = Direction.RIGHT

    shoot = bool(keys[pygame.K_SPACE])
    return PlayerInput(move_direction=direction, shoot=shoot)