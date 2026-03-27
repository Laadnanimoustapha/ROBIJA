"""
==========================================================
  BARDORA - Item & Pickup System
  Collectible items with bob animation and effects
==========================================================
"""

import pygame
import math
import random
from settings import TILESIZE, ITEM_DATA


class Item(pygame.sprite.Sprite):
    """A collectible item that bobs on the ground."""

    def __init__(self, pos, groups, item_type='health_potion'):
        super().__init__(groups)
        self.sprite_type = 'item'
        self.item_type = item_type

        data = ITEM_DATA.get(item_type, ITEM_DATA['coin'])
        self.color = data['color']

        self.base_frames = self._generate_item_sprite(item_type)
        self.frame_index = 0
        self.image = self.base_frames[0]
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-8, -8)

        self.bob_offset = random.uniform(0, math.pi * 2)
        self.bob_time = 0
        self.collected = False

    def _generate_item_sprite(self, item_type):
        """Generate item sprite frames."""
        frames = []
        data = ITEM_DATA.get(item_type, ITEM_DATA['coin'])
        color = data['color']

        for fi in range(4):
            surf = pygame.Surface((24, 24), pygame.SRCALPHA)

            if item_type == 'health_potion':
                body_color = color
                pygame.draw.rect(surf, (180, 180, 200), (8, 4, 8, 4), border_radius=1)
                pygame.draw.rect(surf, body_color, (6, 8, 12, 12), border_radius=3)
                highlight = (min(255, color[0] + 60), min(255, color[1] + 60), min(255, color[2] + 60))
                pygame.draw.rect(surf, highlight, (8, 10, 4, 6), border_radius=1)
                pygame.draw.line(surf, (255, 255, 255), (9, 12), (9, 16), 1)

            elif item_type == 'energy_potion':
                body_color = color
                pygame.draw.rect(surf, (180, 180, 200), (8, 4, 8, 4), border_radius=1)
                pygame.draw.rect(surf, body_color, (6, 8, 12, 12), border_radius=3)
                highlight = (min(255, color[0] + 60), min(255, color[1] + 60), min(255, color[2] + 60))
                pygame.draw.rect(surf, highlight, (8, 10, 4, 6), border_radius=1)
                glow_alpha = int(180 + math.sin(fi * math.pi / 2) * 60)
                glow_surf = pygame.Surface((20, 20), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (*body_color, min(255, glow_alpha // 3)), (10, 10), 10)
                surf.blit(glow_surf, (2, 4))

            elif item_type == 'coin':
                size = 10 + int(math.sin(fi * math.pi / 2) * 1)
                cx, cy = 12, 12
                pygame.draw.circle(surf, (0, 0, 0, 40), (cx + 1, cy + 2), size)
                pygame.draw.circle(surf, color, (cx, cy), size)
                darker = (max(0, color[0] - 40), max(0, color[1] - 40), 0)
                pygame.draw.circle(surf, darker, (cx, cy), size, 2)
                highlight = (min(255, color[0] + 40), min(255, color[1] + 20), min(255, color[2] + 20))
                pygame.draw.circle(surf, highlight, (cx - 2, cy - 2), size // 3)

            frames.append(surf)
        return frames

    def apply_effect(self, player):
        """Apply item effect to the player."""
        data = ITEM_DATA.get(self.item_type, {})

        if self.item_type == 'health_potion':
            player.health = min(player.max_health, player.health + data.get('heal', 30))
        elif self.item_type == 'energy_potion':
            player.energy = min(player.max_energy, player.energy + data.get('restore', 40))
        elif self.item_type == 'coin':
            player.coins += data.get('value', 10)

        self.collected = True
        self.kill()

    def update(self):
        self.bob_time += 0.05
        bob = math.sin(self.bob_time + self.bob_offset) * 3
        self.rect.y = self.rect.y + int(bob * 0.1)

        self.frame_index += 0.05
        if self.frame_index >= len(self.base_frames):
            self.frame_index = 0
        self.image = self.base_frames[int(self.frame_index)]


def spawn_item_drop(pos, groups, drop_type=None):
    """Spawn a random item drop at position."""
    if drop_type is None:
        choices = ['health_potion', 'energy_potion', 'coin', 'coin', 'coin']
        drop_type = random.choice(choices)

    offset_x = random.randint(-15, 15)
    offset_y = random.randint(-15, 15)
    return Item((pos[0] + offset_x, pos[1] + offset_y), groups, drop_type)
