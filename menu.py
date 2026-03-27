"""
==========================================================
  BARDORA - Menu System
  Main menu, pause screen, game over screen
==========================================================
"""

import pygame
import math
import random
from settings import WIDTH, HEIGHT


class MenuParticle:
    """A floating particle for menu background ambiance."""

    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.uniform(1, 3)
        self.speed = random.uniform(0.2, 0.8)
        self.alpha = random.randint(40, 150)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.y -= self.speed
        self.x += math.sin(self.phase + self.y * 0.01) * 0.3
        if self.y < -10:
            self.y = HEIGHT + 10
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        s = max(1, int(self.size))
        surf = pygame.Surface((s * 2, s * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (200, 220, 255, self.alpha), (s, s), s)
        surface.blit(surf, (int(self.x) - s, int(self.y) - s))


class MainMenu:
    """Main menu with animated title and background."""

    def __init__(self):
        self.title_font = pygame.font.Font(None, 82)
        self.subtitle_font = pygame.font.Font(None, 32)
        self.button_font = pygame.font.Font(None, 40)
        self.hint_font = pygame.font.Font(None, 24)

        self.buttons = [
            {'text': '⚔️  START GAME', 'action': 'start'},
            {'text': '❌  QUIT', 'action': 'quit'},
        ]
        self.selected = 0
        self.anim_time = 0

        self.particles = [MenuParticle() for _ in range(60)]

        self.bg_surface = self._create_background()

    def _create_background(self):
        """Create a gradient background."""
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(10 + t * 15)
            g = int(15 + t * 25)
            b = int(35 + t * 45)
            pygame.draw.line(surf, (r, g, b), (0, y), (WIDTH, y))

        for _ in range(80):
            sx = random.randint(0, WIDTH)
            sy = random.randint(0, HEIGHT // 2)
            brightness = random.randint(100, 255)
            size = random.choice([1, 1, 1, 2])
            pygame.draw.circle(surf, (brightness, brightness, brightness), (sx, sy), size)

        return surf

    def handle_input(self, event):
        """Handle menu navigation. Returns action string or None."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                return self.buttons[self.selected]['action']
        return None

    def update(self):
        self.anim_time += 0.02
        for p in self.particles:
            p.update()

    def draw(self, surface):
        surface.blit(self.bg_surface, (0, 0))

        for p in self.particles:
            p.draw(surface)

        title_bob = math.sin(self.anim_time * 2) * 4
        title_text = self.title_font.render("BARDORA", True, (220, 200, 150))
        glow_text = self.title_font.render("BARDORA", True, (255, 230, 160))

        title_x = WIDTH // 2 - title_text.get_width() // 2
        title_y = 140 + int(title_bob)

        glow_surf = pygame.Surface(glow_text.get_size(), pygame.SRCALPHA)
        glow_surf.blit(glow_text, (0, 0))
        glow_surf.set_alpha(int(120 + math.sin(self.anim_time * 3) * 40))
        surface.blit(glow_surf, (title_x, title_y))
        surface.blit(title_text, (title_x, title_y))

        sub = self.subtitle_font.render("A 2.5D Adventure", True, (150, 160, 180))
        surface.blit(sub, (WIDTH // 2 - sub.get_width() // 2, title_y + 70))

        sword_anim = "─═══⚔═══─"
        sword_surf = self.subtitle_font.render(sword_anim, True, (120, 100, 80))
        surface.blit(sword_surf, (WIDTH // 2 - sword_surf.get_width() // 2, title_y + 105))

        for i, btn in enumerate(self.buttons):
            y_pos = 340 + i * 70
            is_selected = (i == self.selected)

            if is_selected:
                pulse = math.sin(self.anim_time * 4) * 5
                box_width = 320 + int(pulse)
                box_x = WIDTH // 2 - box_width // 2
                box_surf = pygame.Surface((box_width, 52), pygame.SRCALPHA)
                pygame.draw.rect(box_surf, (80, 70, 40, 140), (0, 0, box_width, 52), border_radius=10)
                pygame.draw.rect(box_surf, (200, 180, 100, 200), (0, 0, box_width, 52), 2, border_radius=10)
                surface.blit(box_surf, (box_x, y_pos - 8))
                text_color = (255, 240, 180)
            else:
                text_color = (150, 150, 160)

            text_surf = self.button_font.render(btn['text'], True, text_color)
            surface.blit(text_surf, (WIDTH // 2 - text_surf.get_width() // 2, y_pos))

        hint = self.hint_font.render("[W/S] Navigate  •  [ENTER] Select", True, (90, 90, 110))
        surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 50))


class PauseMenu:
    """In-game pause overlay."""

    def __init__(self):
        self.font = pygame.font.Font(None, 60)
        self.button_font = pygame.font.Font(None, 36)
        self.hint_font = pygame.font.Font(None, 24)

        self.buttons = [
            {'text': '▶  RESUME', 'action': 'resume'},
            {'text': '🏠  MAIN MENU', 'action': 'menu'},
        ]
        self.selected = 0
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                return self.buttons[self.selected]['action']
            elif event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                return 'resume'
        return None

    def draw(self, surface):
        self.overlay.fill((0, 0, 0, 150))
        surface.blit(self.overlay, (0, 0))

        title = self.font.render("⏸  PAUSED", True, (220, 220, 230))
        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))

        for i, btn in enumerate(self.buttons):
            y_pos = 320 + i * 60
            is_selected = (i == self.selected)

            if is_selected:
                box_surf = pygame.Surface((280, 46), pygame.SRCALPHA)
                pygame.draw.rect(box_surf, (80, 80, 120, 140), (0, 0, 280, 46), border_radius=8)
                pygame.draw.rect(box_surf, (160, 160, 220), (0, 0, 280, 46), 2, border_radius=8)
                surface.blit(box_surf, (WIDTH // 2 - 140, y_pos - 8))
                color = (255, 255, 255)
            else:
                color = (140, 140, 150)

            text = self.button_font.render(btn['text'], True, color)
            surface.blit(text, (WIDTH // 2 - text.get_width() // 2, y_pos))

        hint = self.hint_font.render("[P] Resume  •  [W/S] Navigate  •  [ENTER] Select", True, (80, 80, 100))
        surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 50))


class GameOverScreen:
    """Game over screen with stats summary."""

    def __init__(self):
        self.title_font = pygame.font.Font(None, 72)
        self.stat_font = pygame.font.Font(None, 32)
        self.button_font = pygame.font.Font(None, 36)
        self.hint_font = pygame.font.Font(None, 24)

        self.buttons = [
            {'text': '🔄  RESTART', 'action': 'restart'},
            {'text': '🏠  MAIN MENU', 'action': 'menu'},
        ]
        self.selected = 0
        self.anim_time = 0
        self.stats = {}
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def set_stats(self, kills=0, coins=0, xp=0):
        self.stats = {'kills': kills, 'coins': coins, 'xp': xp}
        self.anim_time = 0

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                return self.buttons[self.selected]['action']
        return None

    def update(self):
        self.anim_time += 0.03

    def draw(self, surface):
        self.overlay.fill((20, 5, 5, 200))
        surface.blit(self.overlay, (0, 0))

        pulse = math.sin(self.anim_time * 2) * 3
        title = self.title_font.render("GAME OVER", True, (220, 50, 50))
        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 120 + int(pulse)))

        stats_list = [
            f"💀  Enemies Defeated: {self.stats.get('kills', 0)}",
            f"🪙  Coins Collected: {self.stats.get('coins', 0)}",
            f"⭐  XP Earned: {self.stats.get('xp', 0)}",
        ]
        for i, stat in enumerate(stats_list):
            text = self.stat_font.render(stat, True, (200, 200, 210))
            surface.blit(text, (WIDTH // 2 - text.get_width() // 2, 240 + i * 40))

        for i, btn in enumerate(self.buttons):
            y_pos = 400 + i * 60
            is_selected = (i == self.selected)

            if is_selected:
                box_surf = pygame.Surface((280, 46), pygame.SRCALPHA)
                pygame.draw.rect(box_surf, (120, 40, 40, 140), (0, 0, 280, 46), border_radius=8)
                pygame.draw.rect(box_surf, (220, 80, 80), (0, 0, 280, 46), 2, border_radius=8)
                surface.blit(box_surf, (WIDTH // 2 - 140, y_pos - 8))
                color = (255, 220, 220)
            else:
                color = (150, 130, 130)

            text = self.button_font.render(btn['text'], True, color)
            surface.blit(text, (WIDTH // 2 - text.get_width() // 2, y_pos))

        hint = self.hint_font.render("[W/S] Navigate  •  [ENTER] Select", True, (80, 60, 60))
        surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 50))
