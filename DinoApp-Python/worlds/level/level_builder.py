import pygame
from typing import List, Tuple, Optional

from worlds.core.utils import load_img, parse_deco_args
from worlds.entities.enemy import Enemy
from worlds.entities.coin import Coin
from worlds.entities.flag import Flag, Checkpoint
from worlds.entities.sign import Sign
from worlds.core.constants import ASSETS_WORLD, DECOR_ASSETS
from worlds.core.constants import ASSETS_TILES
from worlds.core.constants import (
    TILE,
    ASSETS_WORLD,
    DECOR_SIZES,
    DECOR_TOKENS,
    DECOR_DEFAULT_MODE
)

from dataclasses import dataclass

@dataclass
class Deco:
    image: pygame.Surface
    pos: Tuple[int, int]


# ---------- Helpers de suelo ----------
def ground_top_below(x: int, tiles: List[pygame.Rect], start_bottom: int, world_h: int) -> int:
    """
    Devuelve el top del primer tile en la columna x que esté POR DEBAJO (>=) de start_bottom.
    """
    col_tiles = [t for t in tiles if t.left <= x < t.right]

    if col_tiles:
        below_tops = sorted(t.top for t in col_tiles if t.top >= start_bottom)
        if below_tops:
            return below_tops[0]
        return max(t.top for t in col_tiles)

    return world_h - TILE


def snap_rect_bottom_to_ground(rect: pygame.Rect, tiles: List[pygame.Rect], world_h: int, margin_px: int = 0):
    """Asienta rect.bottom en el primer tile por debajo del bottom actual del rect."""
    y_top = ground_top_below(rect.centerx, tiles, rect.bottom, world_h)
    rect.bottom = y_top + margin_px


# ----------------- Nivel / Mapa -----------------
def build_level(grid: List[str]):
    tiles: List[pygame.Rect] = []
    coins: List[Coin] = []
    enemies: List[Enemy] = []
    checkpoints: List[Checkpoint] = []
    signs: List[Sign] = []
    flag: Optional[Flag] = None
    player_start = (TILE, TILE)

    deco_tokens: List[Tuple[int, int, str, str | None, Tuple[int, int] | None]] = []

    for j, row in enumerate(grid):
        i = 0
        while i < len(row):
            ch = row[i]
            x, y = i * TILE, j * TILE

            if ch == '#':
                tiles.append(pygame.Rect(x, y, TILE, TILE))

            elif ch == 'P':
                player_start = (x, y)

            elif ch == 'C':
                coins.append(Coin(len(coins), (x, y)))

            elif ch == 'E':
                enemies.append(
                    Enemy(
                        idx=len(enemies),
                        pos=(x, y),
                        patrol_left=x - 2 * TILE,
                        patrol_right=x + 3 * TILE
                    )
                )

            elif ch == 'K':
                checkpoints.append(Checkpoint((x, y)))

            elif ch == 'F':
                flag = Flag((x, y))

            elif ch == 'S':
                if i + 1 < len(row) and row[i + 1] == '(':
                    end = row.find(')', i + 2)
                    token = row[i + 2:end] if end != -1 else ""
                    key_map = {"S": "ROCA", "W": "HUEVO", "X": "ARBOLES"}
                    key = key_map.get(token, "ROCA")
                    label = key.title()
                    signs.append(Sign((x, y), key, label))
                    if end != -1:
                        i = end

            elif ch in DECOR_TOKENS:
                name = DECOR_TOKENS[ch]
                mode = None
                size = None

                if i + 1 < len(row) and row[i + 1] == '(':
                    end = row.find(')', i + 2)
                    inside = row[i + 2:end] if end != -1 else ""
                    mode, size = parse_deco_args(inside)

                    if end != -1:
                        i = end

                deco_tokens.append((x, y, name, mode, size))

            i += 1

    world_w = len(grid[0]) * TILE
    world_h = len(grid) * TILE

  

    tile_img = load_img(ASSETS_TILES["ground"], (TILE, TILE), (120, 90, 60))
    bg = load_img(ASSETS_WORLD["mundo_1_bg"], (world_w, 720), (137, 235, 255))


    # --- Alinear elementos al suelo ---
    for e in enemies:
        snap_rect_bottom_to_ground(e.rect, tiles, world_h)
        e.patrol_left = max(0, e.rect.left - 2 * TILE)
        e.patrol_right = min(world_w, e.rect.right + 3 * TILE)

    for k in checkpoints:
        snap_rect_bottom_to_ground(k.rect, tiles, world_h)

    if flag:
        snap_rect_bottom_to_ground(flag.rect, tiles, world_h)

    for s in signs:
        snap_rect_bottom_to_ground(s.rect, tiles, world_h)

    # Spawn de jugador ajustado
    px_center = player_start[0] + TILE // 2
    start_bottom = player_start[1] + 134
    py_top = ground_top_below(px_center, tiles, start_bottom, world_h)

    player_start = (player_start[0], py_top - (134 - 8))

    # ---- Decoraciones ----
    decor_list: List[Deco] = []

    for (dx, dy, name, mode, size) in deco_tokens:
        final_mode = (mode or DECOR_DEFAULT_MODE.get(name, 'g')).lower()
        final_size = size or DECOR_SIZES.get(name)

        img = load_img(DECOR_ASSETS[name], final_size, (200, 200, 200))

        rect = img.get_rect(topleft=(dx, dy))

        if final_mode == 'g':
            ground_y = ground_top_below(rect.centerx, tiles, rect.bottom, world_h)
            rect.bottom = ground_y

        decor_list.append(Deco(img, rect.topleft))

    return (
        tile_img,
        tiles,
        coins,
        enemies,
        checkpoints,
        signs,
        flag,
        player_start,
        bg,
        world_w,
        world_h,
        decor_list
    )
