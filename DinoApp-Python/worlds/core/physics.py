import pygame
from worlds.core.constants import GRAVITY


def move_and_collide_player(player, tiles, enemies_rects=[]):

    # =====================
    # MOVIMIENTO HORIZONTAL
    # =====================
    player.rect.x += player.vel.x

    for tile in tiles:
        if player.rect.colliderect(tile):
            if player.vel.x > 0:  # moviendo a la derecha
                player.rect.right = tile.left
            elif player.vel.x < 0:  # moviendo a la izquierda
                player.rect.left = tile.right

    # Bloqueo por enemigos
    for rect in enemies_rects:
        if player.rect.colliderect(rect):
            if player.vel.x > 0:
                player.rect.right = rect.left
            elif player.vel.x < 0:
                player.rect.left = rect.right

    # =====================
    # MOVIMIENTO VERTICAL
    # =====================
    player.vel.y += GRAVITY
    player.rect.y += player.vel.y

    player.on_ground = False

    for tile in tiles:
        if player.rect.colliderect(tile):
            if player.vel.y > 0:  # cayendo
                player.rect.bottom = tile.top
                player.vel.y = 0
                player.on_ground = True
            elif player.vel.y < 0:  # subiendo
                player.rect.top = tile.bottom
                player.vel.y = 0

    # Bloqueo vertical contra enemigos
    for rect in enemies_rects:
        if player.rect.colliderect(rect):
            if player.vel.y > 0:
                player.rect.bottom = rect.top
                player.vel.y = 0
                player.on_ground = True
            elif player.vel.y < 0:
                player.rect.top = rect.bottom
                player.vel.y = 0
