"""
==========================================================
  BARDORA - UI System
  HUD, Dialog, Minimap, Inventory, Quest Log, Objectives
==========================================================
"""

import pygame
import math
from settings import WIDTH, HEIGHT, TILESIZE, HEALTH_COLOR, ENERGY_COLOR, XP_COLOR, UI_BG_COLOR


class UI:
    """HUD with health, energy, XP, minimap, dialog, inventory, quest log, and objectives."""

    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 22)
        self.title_font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 44)

        self.dialog_text = ""
        self.dialog_speaker = "???"
        self.dialog_timer = 0
        self.dialog_alpha = 0

        self.minimap_size = 150
        self.minimap_surface = pygame.Surface((self.minimap_size, self.minimap_size), pygame.SRCALPHA)

        self.show_inventory = False
        self.show_quest_log = False

    def draw_bar(self, current, maximum, rect, color, label=None):
        """Draw a health/energy/XP bar with gradient fill."""
        bg_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surf, (20, 20, 20, 200), (0, 0, rect.width, rect.height), border_radius=6)
        self.display_surface.blit(bg_surf, rect)

        ratio = max(0, min(1, current / maximum)) if maximum > 0 else 0
        fill_width = int(rect.width * ratio)
        if fill_width > 0:
            fill_surf = pygame.Surface((fill_width, rect.height), pygame.SRCALPHA)
            r, g, b = color
            for y in range(rect.height):
                t = y / rect.height
                shade = 1.0 - t * 0.3
                line_color = (int(r * shade), int(g * shade), int(b * shade), 220)
                pygame.draw.line(fill_surf, line_color, (0, y), (fill_width, y))

            mask_surf = pygame.Surface((fill_width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(mask_surf, (255, 255, 255, 255), (0, 0, fill_width, rect.height), border_radius=6)
            fill_surf.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            self.display_surface.blit(fill_surf, rect)
            
            # Gloss shine
            pygame.draw.line(self.display_surface, (255, 255, 255, 100), (rect.left + 4, rect.top + 4), (rect.left + fill_width - 4, rect.top + 4), 2)

        pygame.draw.rect(self.display_surface, (60, 60, 60), rect, 2, border_radius=6)
        # Gold accent border
        pygame.draw.rect(self.display_surface, (200, 180, 50, 150), rect.inflate(2, 2), 1, border_radius=7)

        if label:
            text = self.small_font.render(label, True, (255, 255, 255))
            text_rect = text.get_rect(center=rect.center)
            self.display_surface.blit(text, text_rect)

    def show_dialog(self, text, speaker="???"):
        """Show a dialog box at the bottom of the screen."""
        self.dialog_text = text
        self.dialog_speaker = speaker
        self.dialog_timer = 200
        self.dialog_alpha = 255

    def draw_dialog(self):
        """Render the dialog box with speaker portrait area."""
        if self.dialog_timer <= 0:
            return

        self.dialog_timer -= 1
        if self.dialog_timer < 30:
            self.dialog_alpha = int(255 * (self.dialog_timer / 30))

        box_width = WIDTH - 100
        box_height = 90
        box_x = 50
        box_y = HEIGHT - 130

        dialog_surf = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        pygame.draw.rect(dialog_surf, (15, 15, 35, min(210, self.dialog_alpha)),
                        (0, 0, box_width, box_height), border_radius=12)
        pygame.draw.rect(dialog_surf, (80, 80, 180, min(160, self.dialog_alpha)),
                        (0, 0, box_width, box_height), 2, border_radius=12)

        accent_surf = pygame.Surface((4, box_height - 16), pygame.SRCALPHA)
        accent_surf.fill((100, 100, 220, min(180, self.dialog_alpha)))
        dialog_surf.blit(accent_surf, (8, 8))

        portrait_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.rect(portrait_surf, (40, 35, 60, min(200, self.dialog_alpha)),
                        (0, 0, 50, 50), border_radius=8)

        portrait_font = pygame.font.Font(None, 38)
        initial = self.dialog_speaker[0] if self.dialog_speaker else "?"
        initial_surf = portrait_font.render(initial, True, (200, 180, 120))
        initial_surf.set_alpha(self.dialog_alpha)
        portrait_surf.blit(initial_surf,
                          (25 - initial_surf.get_width() // 2, 10))
        dialog_surf.blit(portrait_surf, (12, 18))

        speaker_surf = self.small_font.render(self.dialog_speaker, True, (160, 160, 255))
        speaker_surf.set_alpha(self.dialog_alpha)
        dialog_surf.blit(speaker_surf, (72, 12))

        text_surf = self.font.render(self.dialog_text, True, (230, 230, 230))
        text_surf.set_alpha(self.dialog_alpha)
        dialog_surf.blit(text_surf, (72, 42))

        if self.dialog_timer > 30:
            indicator_alpha = int(abs(math.sin(pygame.time.get_ticks() / 300)) * 255)
            indicator = self.small_font.render("Press [E]", True, (180, 180, 255))
            indicator.set_alpha(indicator_alpha)
            dialog_surf.blit(indicator, (box_width - 80, box_height - 24))

        self.display_surface.blit(dialog_surf, (box_x, box_y))

    def draw_minimap(self, world_map, player_pos):
        """Draw a small minimap in the top-right corner."""
        self.minimap_surface.fill((0, 0, 0, 0))

        pygame.draw.rect(self.minimap_surface, (8, 8, 25, 190),
                        (0, 0, self.minimap_size, self.minimap_size), border_radius=10)

        tile_size = max(1, self.minimap_size // max(len(world_map), len(world_map[0])))
        for row_i, row in enumerate(world_map):
            for col_i, cell in enumerate(row):
                x = col_i * tile_size + 2
                y = row_i * tile_size + 2
                if cell == 'x':
                    color = (50, 50, 70, 200)
                elif cell in ('1', '2'):
                    color = (40, 100, 40, 200)
                elif cell == 'D':
                    color = (160, 120, 60, 220)
                elif cell in ('r',):
                    color = (120, 110, 100, 200)
                elif cell in ('w',):
                    color = (40, 100, 200, 200)
                elif cell in ('f', 'b'):
                    color = (140, 100, 60, 200)
                elif cell in ('A', 'G', 'M', 'L', 'H', 'R'):
                    color = (220, 200, 80, 240)
                elif cell == 'e':
                    color = (200, 60, 60, 160)
                elif cell == 'g':
                    color = (60, 140, 55, 180)
                else:
                    color = (70, 110, 60, 120)

                mini_surf = pygame.Surface((max(1, tile_size - 1), max(1, tile_size - 1)), pygame.SRCALPHA)
                mini_surf.fill(color)
                self.minimap_surface.blit(mini_surf, (x, y))

        player_tile_x = int(player_pos[0] / TILESIZE) * tile_size + 2
        player_tile_y = int(player_pos[1] / TILESIZE) * tile_size + 2
        pulse = int(abs(math.sin(pygame.time.get_ticks() / 200)) * 2)
        pygame.draw.circle(self.minimap_surface, (255, 255, 255),
                          (player_tile_x + tile_size // 2, player_tile_y + tile_size // 2), 3 + pulse)
        pygame.draw.circle(self.minimap_surface, (255, 80, 80),
                          (player_tile_x + tile_size // 2, player_tile_y + tile_size // 2), 2 + pulse)

        pygame.draw.rect(self.minimap_surface, (80, 80, 140, 200),
                        (0, 0, self.minimap_size, self.minimap_size), 2, border_radius=10)
        pygame.draw.rect(self.minimap_surface, (200, 180, 50, 180),
                        (0, 0, self.minimap_size, self.minimap_size), 1, border_radius=10)

        self.display_surface.blit(self.minimap_surface, (WIDTH - self.minimap_size - 16, 16))

    def draw_stat_counters(self, player):
        """Draw kill and coin counters."""
        y_start = 94

        kill_text = self.small_font.render(f"Kills: {player.kills}", True, (220, 80, 80))
        self.display_surface.blit(kill_text, (24, y_start))

        coin_text = self.small_font.render(f"Coins: {player.coins}", True, (255, 215, 80))
        self.display_surface.blit(coin_text, (110, y_start))

        level_text = self.small_font.render(f"Lv.{player.level}", True, (200, 220, 255))
        self.display_surface.blit(level_text, (200, y_start))

    def draw_objective(self, quest_system, player=None):
        """Draw the current quest objective in the top area."""
        if not quest_system:
            return

        quest = quest_system.get_current_quest()
        if not quest:
            if quest_system.story_complete:
                obj_text = "Story Complete! Free roam..."
            else:
                return
        else:
            if player:
                obj_text = quest_system.update_objective_display(player)
            else:
                obj_text = quest.get('objective', '')

        obj_w = 320
        obj_h = 50
        obj_x = WIDTH // 2 - obj_w // 2
        obj_y = 4

        obj_surf = pygame.Surface((obj_w, obj_h), pygame.SRCALPHA)
        pygame.draw.rect(obj_surf, (15, 10, 30, 180),
                        (0, 0, obj_w, obj_h), border_radius=8)
        pygame.draw.rect(obj_surf, (120, 100, 60, 140),
                        (0, 0, obj_w, obj_h), 1, border_radius=8)

        title_font = pygame.font.Font(None, 18)
        label = title_font.render("OBJECTIVE", True, (180, 160, 100))
        obj_surf.blit(label, (obj_w // 2 - label.get_width() // 2, 4))

        obj_font = pygame.font.Font(None, 22)
        text = obj_font.render(obj_text, True, (230, 225, 210))
        obj_surf.blit(text, (obj_w // 2 - text.get_width() // 2, 24))

        self.display_surface.blit(obj_surf, (obj_x, obj_y))

    def draw_inventory(self, player):
        """Draw inventory panel when toggled."""
        if not self.show_inventory:
            return

        panel_w, panel_h = 300, 220
        panel_x = WIDTH // 2 - panel_w // 2
        panel_y = HEIGHT // 2 - panel_h // 2

        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (15, 15, 35, 230), (0, 0, panel_w, panel_h), border_radius=12)
        pygame.draw.rect(panel_surf, (80, 80, 160, 200), (0, 0, panel_w, panel_h), 2, border_radius=12)

        title = self.title_font.render("INVENTORY", True, (220, 220, 240))
        panel_surf.blit(title, (panel_w // 2 - title.get_width() // 2, 12))

        pygame.draw.line(panel_surf, (80, 80, 160, 100),
                        (20, 44), (panel_w - 20, 44), 1)

        stats = [
            f"Health: {int(player.health)}/{player.max_health}",
            f"Energy: {int(player.energy)}/{player.max_energy}",
            f"XP: {player.xp}/{player.xp_to_next}",
            f"Attack: {player.attack_damage}",
            f"Coins: {player.coins}",
            f"Kills: {player.kills}",
            f"Level: {player.level}",
        ]

        for i, stat in enumerate(stats):
            text = self.small_font.render(stat, True, (200, 200, 210))
            panel_surf.blit(text, (20, 54 + i * 22))

        self.display_surface.blit(panel_surf, (panel_x, panel_y))

    def draw_quest_log(self, quest_system):
        """Draw quest log panel when toggled."""
        if not self.show_quest_log or not quest_system:
            return

        entries = quest_system.get_quest_log_entries()

        panel_w = 400
        panel_h = min(400, 60 + len(entries) * 60)
        panel_x = WIDTH // 2 - panel_w // 2
        panel_y = HEIGHT // 2 - panel_h // 2

        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (15, 12, 30, 230),
                        (0, 0, panel_w, panel_h), border_radius=12)
        pygame.draw.rect(panel_surf, (140, 120, 60, 200),
                        (0, 0, panel_w, panel_h), 2, border_radius=12)

        title = self.title_font.render("QUEST LOG", True, (220, 200, 140))
        panel_surf.blit(title, (panel_w // 2 - title.get_width() // 2, 12))
        pygame.draw.line(panel_surf, (140, 120, 60, 100),
                        (20, 44), (panel_w - 20, 44), 1)

        y = 54
        for entry in entries:
            if entry['status'] == 'active':
                marker_color = (220, 200, 60)
                marker = ">"
            else:
                marker_color = (80, 180, 80)
                marker = "v"

            marker_surf = self.font.render(marker, True, marker_color)
            panel_surf.blit(marker_surf, (12, y))

            title_color = (240, 230, 200) if entry['status'] == 'active' else (150, 150, 140)
            title_surf = self.small_font.render(entry['title'], True, title_color)
            panel_surf.blit(title_surf, (30, y + 2))

            desc_surf = self.small_font.render(entry['description'], True, (160, 155, 145))
            panel_surf.blit(desc_surf, (30, y + 22))

            y += 52

        hint = self.small_font.render("[J] Close", True, (120, 110, 90))
        panel_surf.blit(hint, (panel_w - hint.get_width() - 12, panel_h - 22))

        self.display_surface.blit(panel_surf, (panel_x, panel_y))

    def draw(self, player_pos, world_map, player=None, quest_system=None):
        """Draw all UI elements."""
        if player:
            # Stats Panel Background
            stats_bg = pygame.Surface((280, 130), pygame.SRCALPHA)
            pygame.draw.rect(stats_bg, (10, 10, 20, 180), (0, 0, 280, 130), border_radius=12)
            pygame.draw.rect(stats_bg, (200, 180, 50, 120), (0, 0, 280, 130), 1, border_radius=12)
            self.display_surface.blit(stats_bg, (10, 10))

            health_color = (230, 57, 70)
            self.draw_bar(player.health, player.max_health,
                         pygame.Rect(20, 20, 200, 20), health_color,
                         f"{int(player.health)}/{player.max_health}")

            energy_color = (69, 123, 157)
            self.draw_bar(player.energy, player.max_energy,
                         pygame.Rect(20, 46, 200, 20), energy_color,
                         f"{int(player.energy)}/{player.max_energy}")

            xp_color = (42, 157, 143)
            self.draw_bar(player.xp, player.xp_to_next,
                         pygame.Rect(20, 72, 200, 14), xp_color,
                         f"XP {player.xp}/{player.xp_to_next}")

            self.draw_stat_counters(player)
            self.draw_inventory(player)
        else:
            self.draw_bar(100, 100, pygame.Rect(20, 20, 200, 20), (230, 57, 70))
            self.draw_bar(100, 100, pygame.Rect(20, 46, 200, 20), (69, 123, 157))

        self.draw_minimap(world_map, player_pos)
        self.draw_objective(quest_system, player)
        self.draw_quest_log(quest_system)
        self.draw_dialog()

        hints = "[WASD] Move  [SPACE] Jump  [X] Attack  [SHIFT] Sprint  [E] Interact  [TAB] Inventory  [J] Quests  [P] Pause"
        hint = self.small_font.render(hints, True, (120, 120, 140))
        self.display_surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 22))
