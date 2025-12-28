import pygame
from typing import Tuple
from worlds.core.constants import GRAVITY, JUMP_VEL, PLAYER_SPEED


class Player(pygame.sprite.Sprite):

    def __init__(self, pos: Tuple[int, int]):
        super().__init__()

        # ---------- ESCALA DE SPRITES ----------
        def _scale(img, factor=0.55):
            w = int(img.get_width() * factor)
            h = int(img.get_height() * factor)
            return pygame.transform.scale(img, (w, h))

        self._scale = _scale

        # ---------- CARGAR Y ESCALAR SPRITES ----------
        self.run_frames = [
            self._scale(pygame.image.load("./sprites/player/idle/idle_2.png").convert_alpha()),
            self._scale(pygame.image.load("./sprites/player/idle/idle_3.png").convert_alpha()),
            self._scale(pygame.image.load("./sprites/player/idle/idle_4.png").convert_alpha()),
            self._scale(pygame.image.load("./sprites/player/idle/idle_5.png").convert_alpha()),
        ]

        self.idle_frame = self._scale(
            pygame.image.load("./sprites/player/idle/idle_0.png").convert_alpha()
        )

        self.jump_frame = self._scale(
            pygame.image.load("./sprites/player/idle/idle_1.png").convert_alpha()
        )

        # ---------- ANIMACIÓN ----------
        self.frame_index = 0
        self.animation_speed = 0.12
        self.anim_timer = 0

        # sprite inicial
        self.image = self.idle_frame

        # ---------- HITBOX / POSICIÓN INICIAL ----------
        # Usamos el tamaño del sprite escalado
        self.rect = self.image.get_rect()
        # Por ahora tomamos pos como topleft (lo mismo que hacía el código viejo)
        self.rect.topleft = pos

        # ---------- FÍSICA ----------
        self.vel = pygame.Vector2(0, 0)
        self.on_ground = False
        self.spawn = pygame.Vector2(self.rect.topleft)
        self.flip_x = False

    # ---------- INPUT ----------
    def handle_input(self, keys, jump_pressed):

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel.x = -PLAYER_SPEED
            self.flip_x = True

        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel.x = PLAYER_SPEED
            self.flip_x = False

        else:
            self.vel.x = 0

        if jump_pressed and self.on_ground:
            self.vel.y = JUMP_VEL
            self.on_ground = False

    # ---------- FÍSICA ----------
    def apply_gravity(self):
        if not self.on_ground:
            self.vel.y += GRAVITY

    # ---------- ANIMACIONES ----------
    def animate(self, dt):

        if not self.on_ground:
            self.image = self.jump_frame

        elif self.vel.x != 0:
            self.anim_timer += dt
            if self.anim_timer >= self.animation_speed:
                self.anim_timer = 0
                self.frame_index = (self.frame_index + 1) % len(self.run_frames)
            self.image = self.run_frames[self.frame_index]

        else:
            self.image = self.idle_frame

        self.image = pygame.transform.flip(self.image, self.flip_x, False)

    # ---------- UPDATE PRINCIPAL ----------
    def update(self, keys, jump_pressed, dt):
        self.handle_input(keys, jump_pressed)
        self.apply_gravity()
        self.animate(dt)

    def respawn(self):
        self.rect.topleft = self.spawn.xy
        self.vel.xy = (0, 0)
