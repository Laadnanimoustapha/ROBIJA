r"""
==========================================================
   ____    _    ____  ____   ___  ____      _
  | __ )  / \  |  _ \|  _ \ / _ \|  _ \    / \
  |  _ \ / _ \ | |_) | | | | | | | |_) |  / _ \
  | |_) / ___ \|  _ <| |_| | |_| |  _ <  / ___ \
  |____/_/   \_\_| \_\____/ \___/|_| \_\/_/   \_\

  A 2.5D Adventure Game — The Shadow Crystal Saga
  Built with Python & Pygame
==========================================================
"""

import pygame
import sys
from settings import (WIDTH, HEIGHT, FPS, WATER_COLOR,
                       STATE_MENU, STATE_PLAYING, STATE_PAUSED,
                       STATE_GAME_OVER, STATE_INTERIOR)
from level import Level
from menu import MainMenu, PauseMenu, GameOverScreen
from debug import debug


class Game:
    """Main game class with state machine: Menu → Playing ↔ Interior → Paused → Game Over."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('BARDORA - The Shadow Crystal Saga')
        self.clock = pygame.time.Clock()

        self.state = STATE_MENU

        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.game_over_screen = GameOverScreen()

        self.level = None

    def start_game(self):
        """Initialize or restart the game level."""
        self.level = Level()
        self.state = STATE_PLAYING

    def run(self):
        """Main game loop with state management."""
        while True:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.state == STATE_MENU:
                    action = self.main_menu.handle_input(event)
                    if action == 'start':
                        self.start_game()
                    elif action == 'quit':
                        pygame.quit()
                        sys.exit()

                elif self.state == STATE_PLAYING:
                    if event.type == pygame.KEYDOWN:
                        if self.level.quest_system.showing_story:
                            if event.key == pygame.K_e:
                                self.level.quest_system.on_dialog_advance_key()
                        elif event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                            self.state = STATE_PAUSED
                            self.pause_menu.selected = 0
                        elif event.key == pygame.K_TAB:
                            self.level.ui.show_inventory = not self.level.ui.show_inventory
                        elif event.key == pygame.K_j:
                            self.level.ui.show_quest_log = not self.level.ui.show_quest_log

                elif self.state == STATE_INTERIOR:
                    if event.type == pygame.KEYDOWN:
                        if self.level.quest_system.showing_story:
                            if event.key == pygame.K_e:
                                self.level.quest_system.on_dialog_advance_key()
                        elif event.key == pygame.K_ESCAPE:
                            self.level.exit_house()
                            self.state = STATE_PLAYING
                        elif event.key == pygame.K_TAB:
                            self.level.ui.show_inventory = not self.level.ui.show_inventory
                        elif event.key == pygame.K_j:
                            self.level.ui.show_quest_log = not self.level.ui.show_quest_log

                elif self.state == STATE_PAUSED:
                    action = self.pause_menu.handle_input(event)
                    if action == 'resume':
                        self.state = STATE_PLAYING
                    elif action == 'menu':
                        self.state = STATE_MENU
                        self.level = None

                elif self.state == STATE_GAME_OVER:
                    action = self.game_over_screen.handle_input(event)
                    if action == 'restart':
                        self.start_game()
                    elif action == 'menu':
                        self.state = STATE_MENU
                        self.level = None

            if self.state == STATE_MENU:
                self.main_menu.update()
                self.main_menu.draw(self.screen)

            elif self.state == STATE_PLAYING:
                self.screen.fill(WATER_COLOR)
                alive = self.level.run(dt)

                if self.level.active_interior:
                    self.state = STATE_INTERIOR
                    continue

                if not alive:
                    self.state = STATE_GAME_OVER
                    self.game_over_screen.set_stats(
                        kills=self.level.player.kills,
                        coins=self.level.player.coins,
                        xp=self.level.player.xp
                    )
                    self.game_over_screen.selected = 0

                quest = self.level.quest_system.get_current_quest()
                chapter = quest['title'] if quest else 'Story Complete!'
                debug(f'FPS: {int(self.clock.get_fps())}  |  {self.level.day_night.get_phase().upper()}  |  {chapter}')

            elif self.state == STATE_INTERIOR:
                self.screen.fill((40, 30, 20))
                alive = self.level.run(dt)

                if not self.level.active_interior:
                    self.state = STATE_PLAYING

            elif self.state == STATE_PAUSED:
                self.screen.fill(WATER_COLOR)
                self.level.visible_sprites.custom_draw(self.level.player)
                from settings import WORLD_MAP
                self.level.ui.draw(
                    (self.level.player.rect.centerx, self.level.player.rect.centery),
                    WORLD_MAP,
                    self.level.player,
                    quest_system=self.level.quest_system
                )
                self.pause_menu.draw(self.screen)

            elif self.state == STATE_GAME_OVER:
                self.screen.fill(WATER_COLOR)
                self.level.visible_sprites.custom_draw(self.level.player)
                self.game_over_screen.update()
                self.game_over_screen.draw(self.screen)

            pygame.display.update()


if __name__ == '__main__':
    game = Game()
    game.run()
