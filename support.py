"""
==========================================================
  BARDORA - Support / Utility Functions
==========================================================
"""

import pygame
import math
from os import walk
from os.path import join


def import_folder(path):
    """Import all images from a folder and return as a list of surfaces."""
    surface_list = []

    for _, __, img_files in walk(path):
        for image in sorted(img_files):
            full_path = join(path, image)
            image_surf = pygame.image.load(full_path).convert_alpha()
            surface_list.append(image_surf)

    return surface_list


def draw_shadow(surface, center, width=40, height=12, alpha=80):
    """Draw an elliptical shadow beneath a sprite."""
    shadow_surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow_surf, (0, 0, 0, alpha), (0, 0, width, height))
    shadow_rect = shadow_surf.get_rect(center=center)
    surface.blit(shadow_surf, shadow_rect)
