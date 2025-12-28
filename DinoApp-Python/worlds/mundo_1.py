import pygame
import random
from typing import Optional

from worlds.level.level_builder import build_level
from worlds.core.camera import Camera
from worlds.entities.player import Player
from worlds.entities.enemy import Enemy
from worlds.core.physics import move_and_collide_player
from worlds.core.constants import TILE, LEVEL_1, WORLD_TARGET_COINS, ASSETS_UI
from worlds.core.utils import draw_text
from worlds.core.save_system import load_save, save_game, ensure_world_slot


class LevelScene:

    def __init__(self, VIEW_W: int, VIEW_H: int, world_id: str = "mundo_1"):

        (self.tile_img,
        self.tiles,
        self.coins,
        self.enemies,
        self.checkpoints,
        self.signs,
        self.flag,
        start,
        self.bg,
        world_w,
        world_h,
        self.decor) = build_level(LEVEL_1)

        self.VIEW_W, self.VIEW_H = VIEW_W, VIEW_H
        self.camera = Camera(world_w, world_h)

        # ---------------- SAVE -----------------
        self.world_id = world_id
        self.save = load_save()
        ensure_world_slot(self.save, self.world_id)
        self.world_slot = self.save["worlds"][self.world_id]

    # ---------------- PLAYER ----------------
        self.player = Player(start)

        # Si ya teníamos posición guardada, la usamos
        if self.world_slot["player_pos"]:
            self.player.rect.topleft = tuple(self.world_slot["player_pos"])
            self.player.spawn = pygame.Vector2(self.player.rect.topleft)
        else:
            # Primera vez en el mundo → lo pegamos al suelo
            self._snap_player_to_ground()

        # ---------------- RESTORE ----------------
        self.coins = [c for c in self.coins if c.idx not in self.world_slot["coins_collected"]]
        for e in self.enemies:
            if e.id in self.world_slot["enemies_defeated"]:
                e.alive = False

        self.expanded = bool(self.world_slot["expanded"])
        if self.expanded:
            self._add_extra_enemies()

        self.enemy_focus: Optional[int] = None
        self.popup_surface = None
        self.level_complete = bool(self.world_slot["completed"])
        self.popup_sign = None

        # ---------------- RECOMPENSAS ----------------
        self.flag_bonus = 10
        self._recompute_rewards()

        # ---------------- TIEMPO ----------------
        self._last_t = pygame.time.get_ticks() / 1000.0
        self._jump_prev = False

        # ================= RETO DE IMÁGENES =================
        self.challenge_images = [
            pygame.image.load(ASSETS_UI["dino1"]).convert_alpha(),
            pygame.image.load(ASSETS_UI["dino2"]).convert_alpha(),
            pygame.image.load(ASSETS_UI["dino3"]).convert_alpha(),
        ]
        self.challenge_images = [
            pygame.transform.scale(img, (150, 150))
            for img in self.challenge_images
        ]
        self.correct_index = random.randint(0, 2)
        self.image_rects = []




    def _snap_player_to_ground(self):
        """
        Baja al jugador en vertical hasta que toque algún tile de suelo.
        Esto evita que 'caiga del cielo' la primera vez.
        """
        test_rect = self.player.rect.copy()

        # límite de seguridad para no bajar infinito
        max_fall = 1000

        for _ in range(max_fall):
            test_rect.y += 1
            # si ya choca con algún tile, nos quedamos justo encima
            if any(test_rect.colliderect(t) for t in self.tiles):
                test_rect.y -= 1
                break

        # aplicamos la posición corregida
        self.player.rect.topleft = test_rect.topleft
        self.player.spawn = pygame.Vector2(self.player.rect.topleft)
        self.player.on_ground = True
        self.player.vel.y = 0


    # =====================================================




    def _recompute_rewards(self):
        map_coins = len(self.coins)
        alive_enemies = sum(1 for e in self.enemies if e.alive)
        bank = self.world_slot["coins_bank"]

        remaining_target = WORLD_TARGET_COINS - self.flag_bonus - map_coins - bank
        if remaining_target < 0:
            remaining_target = 0

        self.enemy_reward = (remaining_target // alive_enemies) if alive_enemies > 0 else 0
        self.enemy_reward_remainder = (remaining_target % alive_enemies) if alive_enemies > 0 else 0

    def _add_extra_enemies(self):
        base_x = max((e.rect.right for e in self.enemies), default=10*TILE) + 5*TILE
        y = 5*TILE

        for k in range(5):
            x = base_x + k * (5*TILE)
            self.enemies.append(Enemy(
                idx=len(self.enemies),
                pos=(x, y),
                patrol_left=x-2*TILE,
                patrol_right=x+3*TILE
            ))

    def save_progress(self):
        self.world_slot["player_pos"] = [int(self.player.rect.left), int(self.player.rect.top)]
        self.world_slot["expanded"] = self.expanded
        self.world_slot["completed"] = self.level_complete
        save_game(self.save)

    # =====================================================
    #                        UPDATE
    # =====================================================

    def update(self, keys):

        now = pygame.time.get_ticks() / 1000.0
        dt = min(0.05, max(0.0, now - self._last_t))
        self._last_t = now

        if self.level_complete:
            return

        # flanco de salto
        jump_now = keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]
        jump_pressed = (not self._jump_prev) and jump_now
        self._jump_prev = jump_now

        # ========== RETO ACTIVO (enemigo con minijuego de imágenes) ==========
        if self.enemy_focus is not None:

            if pygame.mouse.get_pressed()[0]:
                mouse_pos = pygame.mouse.get_pos()

                for i, rect in enumerate(self.image_rects):
                    if rect.collidepoint(mouse_pos):

                        if i == self.correct_index:
                            self._win_vs_enemy(self.enemy_focus)
                        else:
                            self._lose_vs_enemy(self.enemy_focus)

                        self.enemy_focus = None

                        # Nuevo reto
                        random.shuffle(self.challenge_images)
                        self.correct_index = random.randint(0, 2)
                        break

            return  # mientras hay reto, no se mueve el mundo normal

        # ========== MOVIMIENTO JUGADOR ==========
        # Player.update ya debe encargarse de input, anim y gravedad
        self.player.update(keys, jump_pressed, dt)

        # Colisiones con tiles + enemigos vivos
        blocking = [e.rect for e in self.enemies if e.alive]
        move_and_collide_player(self.player, self.tiles, blocking)

        # Movimiento enemigos
        for e in self.enemies:
            if e.alive:
                e.patrol()

        # CAÍDA FUERA DEL MAPA
        if self.player.rect.top > self.VIEW_H + 400:
            self.player.respawn()
            self.save_progress()

        # MONEDAS
        for c in list(self.coins):
            if self.player.rect.colliderect(c.rect):
                self.coins.remove(c)
                self.world_slot["coins_collected"].append(c.idx)
                self.save["total_coins"] += 1
                self.world_slot["coins_bank"] += 1
                self._recompute_rewards()
                self.save_progress()

        # LETREROS (popup de palabra)
        self.popup_sign = None
        for s in self.signs:
            if self.player.rect.colliderect(s.rect):
                self.popup_sign = s
                break

        # CHECKPOINTS
        for k in self.checkpoints:
            if self.player.rect.colliderect(k.rect):
                self.player.spawn.update(k.rect.left, k.rect.top - (self.player.rect.h - 8))

        # ENEMIGOS → activar reto
        for e in self.enemies:
            if e.alive and self.player.rect.colliderect(e.rect):
                self.enemy_focus = e.id
                break

        # BANDERA FINAL
        if self.flag and self.player.rect.colliderect(self.flag.rect):
            self._finish_level()

        # EXPANSIÓN POR PÉRDIDAS
        if not self.expanded and self.world_slot["losses"] > 5:
            self.expanded = True
            self.world_slot["expanded"] = True
            self._add_extra_enemies()
            self._recompute_rewards()
            self.save_progress()

        # actualizar cámara
        self.camera.update_to(self.player.rect)

    # =====================================================
    #                    RESULTADOS
    # =====================================================

    def _win_vs_enemy(self, enemy_idx: int):

        for e in self.enemies:
            if e.idx == enemy_idx and e.alive:
                e.alive = False
                self.world_slot["enemies_defeated"].append(enemy_idx)

                reward = self.enemy_reward
                if self.enemy_reward_remainder > 0:
                    reward += 1
                    self.enemy_reward_remainder -= 1

                self.save["total_coins"] += reward
                self.world_slot["coins_bank"] += reward
                self._recompute_rewards()
                self.save_progress()
                break

    def _lose_vs_enemy(self, enemy_idx: int):

        self.world_slot["losses"] += 1
        push = -200 if not self.player.flip_x else 200
        self.player.rect.x += push
        self.player.rect.x = max(0, self.player.rect.x)
        self.save_progress()

    def _finish_level(self):

        if not self.level_complete:
            self.save["total_coins"] += self.flag_bonus
            self.world_slot["coins_bank"] += self.flag_bonus
            self.level_complete = True
            self.world_slot["completed"] = True
            self.save_progress()

    # =====================================================
    #                        DRAW
    # =====================================================

    def draw(self, screen: pygame.Surface):

        # Fondo fijo
        screen.blit(self.bg, (0, 0))


        # Decoraciones
        for d in self.decor:
            screen.blit(d.image, self.camera.apply_pos(d.pos))

        # Tiles
        for t in self.tiles:
            screen.blit(self.tile_img, self.camera.apply_rect(t))

        # Monedas
        for c in self.coins:
            screen.blit(c.image, self.camera.apply_rect(c.rect))

        # Letreros
        for s in self.signs:
            screen.blit(s.image, self.camera.apply_rect(s.rect))

        # Checkpoints
        for k in self.checkpoints:
            screen.blit(k.image, self.camera.apply_rect(k.rect))

        # Bandera
        if self.flag:
            screen.blit(self.flag.image, self.camera.apply_rect(self.flag.rect))

        # Enemigos
        for e in self.enemies:
            if e.alive:
                screen.blit(e.image, self.camera.apply_rect(e.rect))

        # Jugador
        screen.blit(self.player.image, self.camera.apply_rect(self.player.rect))

        # UI básica
        draw_text(screen, f"Monedas: {self.save['total_coins']}", 24, (30, 30, 30), (20, 20))

        # Popup del letrero (palabra sobre el letrero)
        if self.popup_sign is not None:
            s = self.popup_sign
            p = s.popup
            sign_rect = self.camera.apply_rect(s.rect)
            popup_rect = p.get_rect(midbottom=(sign_rect.centerx, sign_rect.top - 10))

            shadow = pygame.Surface((popup_rect.w+12, popup_rect.h+12), pygame.SRCALPHA)
            shadow.fill((0, 0, 0, 80))
            screen.blit(shadow, shadow.get_rect(center=(popup_rect.centerx+3, popup_rect.centery+6)))
            screen.blit(p, popup_rect)

        # ========== POPUP ENEMIGO (reto imágenes) ==========
        if self.enemy_focus is not None:

            box = pygame.Surface((700, 300), pygame.SRCALPHA)
            box.fill((255, 255, 255, 230))
            br = box.get_rect(center=(self.VIEW_W // 2, self.VIEW_H // 2))
            screen.blit(box, br)

            draw_text(screen, "ELIGE LA IMAGEN CORRECTA", 25, (30, 30, 30),
                    (br.centerx, br.top + 20), center=True)
            
            draw_text(screen, "El bombero apaga el fuego", 20, (30, 30, 30),
                    (br.centerx, br.top + 50), center=True)

            self.image_rects = []
            spacing = 40
            start_x = br.left + 60
            y = br.top + 90

            for i, img in enumerate(self.challenge_images):
                rect = img.get_rect(topleft=(start_x + i * (150 + spacing), y))
                self.image_rects.append(rect)
                screen.blit(img, rect)

        # ========== VICTORIA ==========
        if self.level_complete:

            overlay = pygame.Surface((self.VIEW_W, self.VIEW_H), pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 230))
            screen.blit(overlay, (0, 0))

            draw_text(screen, "¡Nivel completado!", 56, (20, 100, 40),
                      (self.VIEW_W // 2, self.VIEW_H // 2 - 20), center=True)

            draw_text(screen,
                    f"Bonus de bandera: +{self.flag_bonus} monedas",
                    28, (30, 30, 30),
                      (self.VIEW_W // 2, self.VIEW_H // 2 + 30),
                    center=True)

            draw_text(screen,
                    "ESC para volver al menú",
                    24, (50, 50, 50),
                      (self.VIEW_W // 2, self.VIEW_H // 2 + 70),
                    center=True)
