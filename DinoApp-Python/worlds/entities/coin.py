import pygame
from worlds.core.utils import load_img
from typing import Tuple


class Coin(pygame.sprite.Sprite):
  def __init__(self, idx:int, pos:Tuple[int,int]):
    super().__init__()
    size = 32
    self.image = load_img("./sprites/worlds/Moneda.png", (size,size), (240,220,0))
    self.rect = self.image.get_rect(center=(pos[0]+32, pos[1]+32))
    self.idx = idx