import pygame

# Ajusta esta ruta según tu carpeta real
ENEMY_IMAGE_PATH = "./sprites/enemy/Villano 1.png"


class Enemy(pygame.sprite.Sprite):
    def __init__(self, idx, pos, patrol_left, patrol_right):
        super().__init__()
        self.id = idx

        # ----- CARGAR SPRITE -----
        try:
            base_img = pygame.image.load(ENEMY_IMAGE_PATH).convert_alpha()
        except Exception as e:
            print("ERROR cargando enemigo:", ENEMY_IMAGE_PATH, "→", e)
            base_img = pygame.Surface((40, 40), pygame.SRCALPHA)
            base_img.fill((200, 50, 50))

        # ----- TAMAÑO FIJO -----
        # Cambia estas dimensiones a las que necesites EXACTAMENTE
        FINAL_W =100      # ancho final del enemigo
        FINAL_H = 100      # alto final del enemigo

        self.base_image = pygame.transform.scale(base_img, (FINAL_W, FINAL_H))

        self.image = self.base_image
        self.rect = self.image.get_rect(topleft=pos)

        # ----- MOVIMIENTO -----
        self.speed = 2
        self.vel_x = self.speed

        self.patrol_left = patrol_left
        self.patrol_right = patrol_right

        self.flip_x = False
        self.alive = True

    def _update_flip(self):
        """Voltea el sprite según la dirección."""
        moving_left = self.vel_x < 0

        if moving_left and not self.flip_x:
            self.flip_x = True
            self.image = pygame.transform.flip(self.base_image, True, False)

        elif not moving_left and self.flip_x:
            self.flip_x = False
            self.image = self.base_image

    def patrol(self):
        """Movimiento de ida y vuelta."""
        if not self.alive:
            return

        self.rect.x += self.vel_x

        if self.rect.left <= self.patrol_left:
            self.rect.left = self.patrol_left
            self.vel_x *= -1

        if self.rect.right >= self.patrol_right:
            self.rect.right = self.patrol_right
            self.vel_x *= -1

        self._update_flip()
