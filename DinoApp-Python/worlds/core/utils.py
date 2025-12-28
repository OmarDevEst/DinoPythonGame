import pygame
from typing import Tuple



def load_img(path: str, size: Tuple[int,int] | None = None, fallback=(180,180,180)):
  try:
    img = pygame.image.load(path).convert_alpha()
    if size:
      img = pygame.transform.smoothscale(img, size)
    return img
  except Exception:
    s = pygame.Surface(size or (64,64), pygame.SRCALPHA)
    s.fill((*fallback, 255))
    pygame.draw.rect(s, (70,70,70), s.get_rect(), 3, border_radius=10)
    return s




def draw_text(surface, text, size, color, pos, center=False):
  font = pygame.font.SysFont("arialrounded", size)
  img = font.render(text, True, color)
  rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
  surface.blit(img, rect)
  return rect




def parse_deco_args(s: str):
  if not s:
    return None, None
  parts = [p.strip() for p in s.split(',') if p.strip()]
  mode = None
  size = None
  if parts:
    if parts[0].lower() in ('g','f','m'):
      mode = parts[0].lower()
  if len(parts) >= 3 and parts[1].isdigit() and parts[2].isdigit():
    size = (int(parts[1]), int(parts[2]))
  elif len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
    size = (int(parts[0]), int(parts[1]))
    