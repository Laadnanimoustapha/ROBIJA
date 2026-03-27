"""
==========================================================
  BARDORA - Tile (Obstacle / Entity)
==========================================================
"""

import pygame
import math
import random
from settings import TILESIZE


class Tile(pygame.sprite.Sprite):
    """A tile sprite representing obstacles, walls, or world objects."""

    def __init__(self, pos, groups, sprite_type, surface=None):
        super().__init__(groups)
        self.sprite_type = sprite_type

        if surface:
            self.image = surface
        else:
            if sprite_type == 'invisible':
                self.image = pygame.Surface((TILESIZE, TILESIZE))
                self.image.fill((0, 0, 0, 0))
                self.image.set_colorkey((0, 0, 0))
                self.image = self.image.convert_alpha()

            elif sprite_type == 'object':
                self.image = pygame.Surface((TILESIZE, int(TILESIZE * 1.5)), pygame.SRCALPHA)
                trunk_rect = pygame.Rect(TILESIZE // 2 - 6, int(TILESIZE * 0.8), 12, int(TILESIZE * 0.7))
                pygame.draw.rect(self.image, (101, 67, 33), trunk_rect)
                pygame.draw.circle(self.image, (34, 120, 50), (TILESIZE // 2, int(TILESIZE * 0.5)), TILESIZE // 3)
                pygame.draw.circle(self.image, (45, 140, 60), (TILESIZE // 2 - 8, int(TILESIZE * 0.4)), TILESIZE // 4)
                pygame.draw.circle(self.image, (50, 150, 65), (TILESIZE // 2 + 8, int(TILESIZE * 0.45)), TILESIZE // 4)
                self.image = self.image.convert_alpha()

            elif sprite_type == 'structure':
                self.image = pygame.Surface((TILESIZE * 2, int(TILESIZE * 2.5)), pygame.SRCALPHA)
                w, h = self.image.get_size()
                pygame.draw.rect(self.image, (160, 130, 100), (4, int(h * 0.35), w - 8, int(h * 0.65)))
                pygame.draw.polygon(self.image, (140, 60, 50), [
                    (0, int(h * 0.38)),
                    (w // 2, 0),
                    (w, int(h * 0.38))
                ])
                pygame.draw.rect(self.image, (80, 50, 30), (w // 2 - 10, int(h * 0.7), 20, int(h * 0.3)))
                pygame.draw.rect(self.image, (180, 220, 240), (12, int(h * 0.5), 16, 14))
                pygame.draw.rect(self.image, (180, 220, 240), (w - 28, int(h * 0.5), 16, 14))
                chimney_x = w - 24
                pygame.draw.rect(self.image, (120, 80, 60), (chimney_x, int(h * 0.2), 10, int(h * 0.18)))
                self.image = self.image.convert_alpha()

            elif sprite_type == 'rock':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                base_color = random.choice([(140, 135, 125), (130, 125, 118), (150, 142, 130)])
                points = [
                    (10, TILESIZE - 10),
                    (5, TILESIZE // 2),
                    (15, 10),
                    (TILESIZE // 2, 5),
                    (TILESIZE - 12, 12),
                    (TILESIZE - 6, TILESIZE // 2),
                    (TILESIZE - 8, TILESIZE - 10),
                ]
                pygame.draw.polygon(self.image, base_color, points)
                lighter = tuple(min(255, c + 25) for c in base_color)
                pygame.draw.polygon(self.image, lighter, points[:4])
                darker = tuple(max(0, c - 20) for c in base_color)
                pygame.draw.polygon(self.image, base_color, points, 2)
                pygame.draw.line(self.image, darker, (20, 20), (40, 30), 1)
                self.image = self.image.convert_alpha()

            elif sprite_type == 'fence':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                wood_color = (120, 85, 50)
                dark_wood = (90, 60, 35)
                post_w = 8
                pygame.draw.rect(self.image, wood_color, (4, 10, post_w, TILESIZE - 10))
                pygame.draw.rect(self.image, wood_color, (TILESIZE - 12, 10, post_w, TILESIZE - 10))
                pygame.draw.rect(self.image, dark_wood, (2, 20, TILESIZE - 4, 6))
                pygame.draw.rect(self.image, dark_wood, (2, 40, TILESIZE - 4, 6))
                for px in [4, TILESIZE - 12]:
                    pygame.draw.rect(self.image, (100, 70, 40), (px, 6, post_w, 6), border_radius=2)
                self.image = self.image.convert_alpha()

            elif sprite_type == 'water':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                self.image.fill((40, 120, 200, 180))
                self.image = self.image.convert_alpha()

            elif sprite_type == 'bridge':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                plank_color = (140, 100, 60)
                for i in range(8):
                    y = i * 8
                    shade = random.randint(-10, 10)
                    c = tuple(max(0, min(255, plank_color[j] + shade)) for j in range(3))
                    pygame.draw.rect(self.image, c, (4, y, TILESIZE - 8, 7))
                    pygame.draw.line(self.image, (100, 70, 40), (4, y + 7), (TILESIZE - 4, y + 7), 1)
                rail_color = (110, 75, 45)
                pygame.draw.rect(self.image, rail_color, (2, 0, 4, TILESIZE))
                pygame.draw.rect(self.image, rail_color, (TILESIZE - 6, 0, 4, TILESIZE))
                self.image = self.image.convert_alpha()

            elif sprite_type == 'grass_patch':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                for _ in range(20):
                    gx = random.randint(4, TILESIZE - 4)
                    gy = random.randint(TILESIZE // 2, TILESIZE - 4)
                    gl = random.randint(8, 18)
                    color = random.choice([
                        (50, 140, 55), (40, 130, 45), (60, 155, 60), (45, 120, 40)
                    ])
                    sway = random.randint(-3, 3)
                    pygame.draw.line(self.image, color, (gx, gy), (gx + sway, gy - gl), 2)
                self.image = self.image.convert_alpha()

            elif sprite_type == 'wall':
                self.image = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)
                base = (90, 75, 65)
                self.image.fill(base)
                mortar = (70, 58, 50)
                for row in range(0, TILESIZE, 16):
                    pygame.draw.line(self.image, mortar, (0, row), (TILESIZE, row), 1)
                    offset = 16 if (row // 16) % 2 == 0 else 0
                    for col in range(offset, TILESIZE, 32):
                        pygame.draw.line(self.image, mortar, (col, row), (col, row + 16), 1)
                self.image = self.image.convert_alpha()

            else:
                self.image = pygame.Surface((TILESIZE, TILESIZE))
                self.image.fill('grey')

        self.rect = self.image.get_rect(topleft=pos)
        y_offset = self.image.get_height()
        self.hitbox = self.rect.inflate(0, -10)


class WaterTile(pygame.sprite.Sprite):
    """Animated water tile with wave effect."""

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.sprite_type = 'water'
        self.pos = pos
        self.frame_index = 0
        self.animation_speed = 0.04
        self.frames = self._generate_frames()
        self.image = self.frames[0]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(0, 0)

    def _generate_frames(self):
        frames = []
        for fi in range(8):
            surf = pygame.Surface((TILESIZE, TILESIZE), pygame.SRCALPHA)

            base_blue = (40, 110, 190, 200)
            surf.fill(base_blue)

            for wx in range(0, TILESIZE, 6):
                wave_y = int(math.sin((wx + fi * 8) * 0.15) * 3) + TILESIZE // 3
                highlight = (80, 160, 240, 120)
                pygame.draw.line(surf, highlight, (wx, wave_y), (wx + 5, wave_y), 2)

            for wx in range(0, TILESIZE, 8):
                wave_y2 = int(math.sin((wx + fi * 6) * 0.12 + 2) * 2) + TILESIZE * 2 // 3
                highlight2 = (100, 180, 250, 80)
                pygame.draw.line(surf, highlight2, (wx, wave_y2), (wx + 6, wave_y2), 1)

            if fi % 3 == 0:
                sx = random.randint(5, TILESIZE - 5)
                sy = random.randint(5, TILESIZE - 5)
                pygame.draw.circle(surf, (180, 220, 255, 100), (sx, sy), 2)

            frames.append(surf)
        return frames

    def update(self):
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        self.image = self.frames[int(self.frame_index)]


class AnimatedTile(pygame.sprite.Sprite):
    """An animated decoration tile (e.g., sparkle)."""

    def __init__(self, pos, groups, frames=None):
        super().__init__(groups)
        self.sprite_type = 'decoration'
        self.frame_index = 0
        self.animation_speed = 0.1

        if frames:
            self.frames = frames
        else:
            self.frames = []
            for i in range(4):
                surf = pygame.Surface((16, 16), pygame.SRCALPHA)
                radius = 4 + i
                alpha = 255 - i * 40
                color = (200, 230, 255, alpha)
                pygame.draw.circle(surf, color, (8, 8), radius)
                self.frames.append(surf)

        self.image = self.frames[0]
        self.rect = self.image.get_rect(topleft=pos)

    def animate(self):
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        self.image = self.frames[int(self.frame_index)]

    def update(self):
        self.animate()
