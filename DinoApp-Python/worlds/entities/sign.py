import pygame
from worlds.core.utils import load_img


class Sign(pygame.sprite.Sprite):
  def __init__(self, pos, word_key: str, label: str = ""):
    super().__init__()
    self.image_base = load_img("./sprites/worlds/Letrero.png", (60,60), (210,180,120))
    self.rect = self.image_base.get_rect(midbottom=(pos[0]+32, pos[1]+64))
    self.word_key = word_key
    self.popup = load_img("./sprites/worlds/words/" + word_key + ".png", (220,110), (255,255,255))
    self.label = label
    self.image = self._render_label()


def _render_label(self):
  surf = self.image_base.copy()
  if self.label:
    font = pygame.font.SysFont("arialrounded", 18, bold=True)
  text_img = font.render(self.label, True, (30,20,10))
  rect = text_img.get_rect(center=(surf.get_width()//2, surf.get_height()//3))
  surf.blit(text_img, rect)
  return surf