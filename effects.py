"""
==========================================================
  BARDORA - Visual Effects System
  Day/night cycle, weather, screen effects
==========================================================
"""

import pygame
import math
import random
from settings import WIDTH, HEIGHT, DAY_CYCLE_DURATION, TIME_PHASES


class DayNightCycle:
    """Dynamic day/night lighting overlay."""

    def __init__(self):
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.time = 0.2
        self.speed = 1.0 / DAY_CYCLE_DURATION

    def get_phase(self):
        """Return current time phase name."""
        for phase, (start, end) in TIME_PHASES.items():
            if start <= self.time < end:
                return phase
        return 'day'

    def get_overlay_color(self):
        """Get the lighting overlay color based on time."""
        phase = self.get_phase()

        if phase == 'dawn':
            t = (self.time - 0.0) / 0.15
            r = int(40 + t * (-40))
            g = int(20 + t * (-20))
            b = int(80 + t * (-80))
            a = int(100 - t * 80)
            return (max(0, r), max(0, g), max(0, b), max(0, a))

        elif phase == 'day':
            return (0, 0, 0, 0)

        elif phase == 'dusk':
            t = (self.time - 0.55) / 0.15
            r = int(t * 60)
            g = int(t * 20)
            b = int(t * 40)
            a = int(t * 90)
            return (r, g, b, a)

        elif phase == 'night':
            t = (self.time - 0.7) / 0.3
            base_a = 90
            pulse = math.sin(self.time * math.pi * 8) * 10
            r = 15
            g = 10
            b = int(50 + t * 30)
            a = int(base_a + t * 30 + pulse)
            return (r, g, min(255, b), min(180, a))

        return (0, 0, 0, 0)

    def update(self, dt):
        self.time += self.speed * dt
        if self.time >= 1.0:
            self.time = 0.0

    def draw(self, surface):
        color = self.get_overlay_color()
        if color[3] > 0:
            self.overlay.fill(color)
            surface.blit(self.overlay, (0, 0))


class WeatherSystem:
    """Rain and fog effects."""

    def __init__(self):
        self.rain_drops = []
        self.raining = False
        self.rain_timer = 0
        self.rain_interval = random.randint(1200, 3000)
        self.rain_duration = 0
        self.fog_alpha = 0
        self.fog_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def start_rain(self):
        self.raining = True
        self.rain_duration = random.randint(600, 1800)
        self.rain_drops = []
        for _ in range(200):
            self.rain_drops.append({
                'x': random.randint(0, WIDTH),
                'y': random.randint(-HEIGHT, HEIGHT),
                'speed': random.uniform(8, 16),
                'length': random.randint(6, 14),
            })

    def stop_rain(self):
        self.raining = False
        self.rain_drops = []

    def update(self, dt):
        self.rain_timer += 1

        if not self.raining:
            if self.rain_timer >= self.rain_interval:
                self.rain_timer = 0
                self.rain_interval = random.randint(1200, 3000)
                self.start_rain()
        else:
            self.rain_duration -= 1
            if self.rain_duration <= 0:
                self.stop_rain()

        if self.raining:
            for drop in self.rain_drops:
                drop['y'] += drop['speed']
                drop['x'] += 2
                if drop['y'] > HEIGHT:
                    drop['y'] = random.randint(-50, 0)
                    drop['x'] = random.randint(0, WIDTH)

            self.fog_alpha = min(30, self.fog_alpha + 0.3)
        else:
            self.fog_alpha = max(0, self.fog_alpha - 0.5)

    def draw(self, surface):
        if self.raining:
            for drop in self.rain_drops:
                end_x = drop['x'] + 2
                end_y = drop['y'] + drop['length']
                pygame.draw.line(surface, (180, 200, 255, 120),
                                (int(drop['x']), int(drop['y'])),
                                (int(end_x), int(end_y)), 1)

        if self.fog_alpha > 0:
            self.fog_surface.fill((200, 210, 230, int(self.fog_alpha)))
            surface.blit(self.fog_surface, (0, 0))


class ScreenEffects:
    """Screen shake, fade, damage flash, floating damage numbers."""

    def __init__(self):
        self.shake_amount = 0
        self.shake_duration = 0

        self.flash_color = None
        self.flash_duration = 0
        self.flash_alpha = 0

        self.fade_alpha = 255
        self.fading_in = True
        self.fade_speed = 5

        self.damage_numbers = []

        self.flash_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def screen_shake(self, amount=6, duration=10):
        self.shake_amount = amount
        self.shake_duration = duration

    def damage_flash(self):
        self.flash_color = (255, 0, 0)
        self.flash_duration = 8
        self.flash_alpha = 80

    def add_damage_number(self, pos, amount, color=(255, 80, 80)):
        """Add a floating damage number."""
        self.damage_numbers.append({
            'x': pos[0],
            'y': pos[1],
            'amount': int(amount),
            'color': color,
            'timer': 60,
            'max_timer': 60,
            'vy': -2,
        })

    def get_shake_offset(self):
        if self.shake_duration > 0:
            ox = random.randint(-self.shake_amount, self.shake_amount)
            oy = random.randint(-self.shake_amount, self.shake_amount)
            return (ox, oy)
        return (0, 0)

    def update(self, dt):
        if self.shake_duration > 0:
            self.shake_duration -= 1
            if self.shake_duration <= 0:
                self.shake_amount = 0

        if self.flash_duration > 0:
            self.flash_duration -= 1
            self.flash_alpha = int(80 * (self.flash_duration / 8))

        if self.fading_in and self.fade_alpha > 0:
            self.fade_alpha = max(0, self.fade_alpha - self.fade_speed)

        for dn in self.damage_numbers:
            dn['timer'] -= 1
            dn['y'] += dn['vy']
            dn['vy'] -= 0.02
        self.damage_numbers = [d for d in self.damage_numbers if d['timer'] > 0]

    def draw(self, surface, offset=(0, 0)):
        if self.flash_duration > 0 and self.flash_color:
            self.flash_surface.fill((*self.flash_color, self.flash_alpha))
            surface.blit(self.flash_surface, (0, 0))

        if self.fade_alpha > 0:
            fade_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fade_surf.fill((0, 0, 0, self.fade_alpha))
            surface.blit(fade_surf, (0, 0))

        font = pygame.font.Font(None, 28)
        for dn in self.damage_numbers:
            alpha = int(255 * (dn['timer'] / dn['max_timer']))
            text = font.render(str(dn['amount']), True, dn['color'])
            text.set_alpha(alpha)
            sx = dn['x'] - offset[0]
            sy = dn['y'] - offset[1]
            surface.blit(text, (int(sx) - text.get_width() // 2, int(sy)))


class LightingSystem:
    """Handles dynamic lighting, vignettes, and glow effects with caching."""

    def __init__(self):
        self.surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.player_light_radius = 160
        
        # Pre-render the "light hole" (subtractive mask)
        # This is a black square with a transparent gradient circle in the middle
        self.light_mask = pygame.Surface((self.player_light_radius * 2, self.player_light_radius * 2), pygame.SRCALPHA)
        self.light_mask.fill((0, 0, 0, 255)) # Start fully opaque
        
        # Draw gradient alpha circle (transparent center, opaque edges)
        # We want to SUBTRACT alpha from the base layer? 
        # Easier: The base layer is the dark overlay. We want to remove darkness.
        # So we use BLEND_RGBA_SUB. We want to subtract ALPHA or COLOR?
        # If we have (0,0,0,200) darkness. We want (0,0,0,0) at center.
        # So we subtract (0,0,0,200). 
        # Let's create a "hole" image that has (0,0,0,255) at center and fades to (0,0,0,0).
        # Then we BLEND_RGBA_SUB this from the darkness overlay.
        
        self.light_hole = pygame.Surface((self.player_light_radius * 2, self.player_light_radius * 2), pygame.SRCALPHA)
        self.light_hole.fill((0, 0, 0, 0))
        
        # Create gradient for the hole
        center = (self.player_light_radius, self.player_light_radius)
        for r in range(self.player_light_radius, 0, -2):
            # Alpha controls how much darkness we remove. 
            # 255 remove = fully clear.
            alpha = int(255 * (1 - (r / self.player_light_radius)**2)) # quadratic falloff looks better
            pygame.draw.circle(self.light_hole, (0, 0, 0, alpha), center, r)

        # Pre-render the "warm glow" (additive)
        glow_radius = 100
        self.glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        center_glow = (glow_radius, glow_radius)
        for r in range(glow_radius, 0, -2):
            alpha = int(60 * (1 - r/glow_radius))
            pygame.draw.circle(self.glow_surf, (255, 200, 100, alpha), center_glow, r)


    def update(self, dt):
        pass

    def draw(self, surface, player_rect, offset, day_phase):
        """Draw lighting overlay based on day phase."""
        if day_phase == 'day':
            return
        
        darkness = 0
        if day_phase == 'night':
             darkness = 190
        elif day_phase == 'dusk' or day_phase == 'dawn':
             darkness = 90
        
        # 1. Fill dynamic overlay with darkness (Fast)
        self.surface.fill((10, 10, 25, darkness))

        px = player_rect.centerx - offset[0]
        py = player_rect.centery - offset[1]

        # 2. Subtract the light hole (Fast Blit)
        # We offset the blit position so the hole is centered on player
        hole_pos = (px - self.player_light_radius, py - self.player_light_radius)
        self.surface.blit(self.light_hole, hole_pos, special_flags=pygame.BLEND_RGBA_SUB)

        # 3. Draw the dark overlay to screen (Fast Blit)
        surface.blit(self.surface, (0, 0))

        # 4. Add the warm glow on top (Fast Blit)
        glow_radius = self.glow_surf.get_width() // 2
        glow_pos = (px - glow_radius, py - glow_radius)
        surface.blit(self.glow_surf, glow_pos, special_flags=pygame.BLEND_RGBA_ADD)

