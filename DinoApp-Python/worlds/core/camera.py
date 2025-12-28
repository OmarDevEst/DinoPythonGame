import pygame
from worlds.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT


class Camera:
    def __init__(self, world_width, world_height):
        self.world_width = world_width
        self.world_height = world_height

        self.offset = pygame.Vector2(0, 0)

    def update_to(self, target_rect):
        # Centrar la cámara en el jugador
        x = -target_rect.centerx + SCREEN_WIDTH // 2
        y = -target_rect.centery + SCREEN_HEIGHT // 2

        # Limitar cámara a los bordes del mapa
        x = min(0, x)
        y = min(0, y)
        x = max(-(self.world_width - SCREEN_WIDTH), x)
        y = max(-(self.world_height - SCREEN_HEIGHT), y)

        self.offset.x = x
        self.offset.y = y

    # >>> ESTE ES EL QUE FALTABA <<<
    def apply_rect(self, rect: pygame.Rect):
        return rect.move(self.offset)

