# Battle City

A 2D arcade tank shooter inspired by the classic *Battle City*, built in Python with `pygame-ce` following a clean layered architecture (`domain`, `application`, `infrastructure`).

## Features

- **4 Enemy Tank Types & 4 Ammo Types**
  - **Simple**: 1 HP, Weak ammo
  - **Rapid Fire**: 2 HP, fast reload, Incendiary ammo (burns `Forest` blocks)
  - **Fast**: 1 HP, high movement speed, Normal ammo
  - **Armored**: 4 HP, Concrete-Piercing ammo (destroys `Concrete` blocks)
- **Dynamic AI Strategies**: Enemies use `Patrol`, `ChasePlayer`, and `RushBase` behaviors and switch tactics periodically during gameplay.
- **5 Terrain & Obstacle Types** (plus `Base`):
  - **Brick** (`#`): Blocks tanks and bullets; destructible.
  - **Concrete** (`@`): Blocks tanks and bullets; only destroyed by Concrete-Piercing ammo.
  - **Water** (`~`): Blocks tanks, allows bullets to pass over.
  - **Bush** (`*`): Walkable and shootable; renders above tanks for cover.
  - **Forest** (`%`): Walkable and shootable; renders above tanks and burns when hit by Incendiary ammo.
  - **Base** (`B`): Must be defended; losing it ends the game.
- **5 Collectible Bonuses** (dropped by destroyed enemies):
  - `B` **Bomb**: Destroys all enemy tanks currently on the map.
  - `+` **Life**: Grants +1 extra life.
  - `$` **Score**: Grants +500 points.
  - `S` **Speed**: Temporary movement speed boost.
  - `I` **Invincibility**: Temporary 5-second shield against incoming bullets.
- **4 Levels**: Progressive maps loaded from `levels/level_1.txt` through `levels/level_4.txt` with persistent lives and score.

## Project Structure

```text
battle_city/
  main.py
  application/
    __init__.py
    game_engine.py
  domain/
    __init__.py
    ai.py
    block.py
    bullet.py
    game_state.py
    geometry.py
    level.py
    shot.py
    tank.py
    bonus/
      __init__.py
      bomb.py
      bonus.py
      invincibility.py
      life.py
      score.py
      speed.py
  infrastructure/
    __init__.py
    level_loader.py
    pygame_input.py
    pygame_renderer.py
  levels/
    level_1.txt
    level_2.txt
    level_3.txt
    level_4.txt
  tests/
    test_game_engine.py
```

## Architecture

- **`domain`**: Pure game entities, value objects, rules, AI strategies, and bonuses with zero dependency on `pygame`.
- **`application`**: `GameEngine` orchestrating movement, collision detection, projectile hits, bonus pickups, and win/loss conditions.
- **`infrastructure`**: `pygame-ce` rendering, keyboard input handling, and text-file level loading.

## Requirements & Setup

- Python 3.10+ (tested on Python 3.14)
- `pygame-ce`
- `pytest` (optional, for running unit tests)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install pygame-ce pytest
```

## Running the Game & Tests

Start the game from the project root:

```bash
python main.py
```

Run the unit test suite:

```bash
pytest
```

## Controls

| Key | Action |
| :--- | :--- |
| `W A S D` / Arrow Keys | Move tank |
| `Space` | Shoot |
| `R` | Next level (on `YOU WIN!`) / Restart (on `GAME OVER` or `VICTORY`) |
