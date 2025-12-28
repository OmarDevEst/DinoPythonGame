import pygame
from worlds.core.utils import load_img


class Flag(pygame.sprite.Sprite):
  def __init__(self, pos):
    super().__init__()
    self.image = load_img("./sprites/worlds/Checkpoint.png", (48,96), (100,200,255))
    self.rect = self.image.get_rect(bottomleft=(pos[0], pos[1]+64))


class Checkpoint(pygame.sprite.Sprite):
  def __init__(self, pos):
    super().__init__()
    self.image = load_img("./sprites/worlds/Checkpoint.png", (120,120), (180,220,255))
    self.rect = self.image.get_rect(bottomleft=(pos[0], pos[1]+64))