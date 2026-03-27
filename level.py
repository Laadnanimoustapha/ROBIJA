"""
==========================================================
  BARDORA - Level Manager
  World creation, combat, Y-sort camera, house doors,
  quest integration, sprite management
==========================================================
"""

import pygame
import random
import math
from settings import TILESIZE, WORLD_MAP, WIDTH, HEIGHT, HOUSE_INTERIORS
from tile import Tile, AnimatedTile, WaterTile
from player import Player
from npc import NPC, HouseDoor, InteriorRoom, MAP_NPC_CODES
from enemy import Enemy
from items import Item, spawn_item_drop
from particles import ParticleEmitter
from effects import DayNightCycle, WeatherSystem, ScreenEffects
from quest_system import QuestSystem


class YSortCameraGroup(pygame.sprite.Group):
    """Custom sprite group with Y-sort draw and lerp-based camera follow."""

    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.half_width = self.display_surface.get_size()[0] // 2
        self.half_height = self.display_surface.get_size()[1] // 2
        self.offset = pygame.math.Vector2()
        self.target_offset = pygame.math.Vector2()
        self.camera_lerp = 0.08

        self.floor_surface = None
        self.floor_rect = None

    def create_floor(self, world_map):
        """Generate a procedural ground texture."""
        map_width = len(world_map[0]) * TILESIZE
        map_height = len(world_map) * TILESIZE
        self.floor_surface = pygame.Surface((map_width, map_height))

        base_color = (72, 120, 58)
        self.floor_surface.fill(base_color)

        for x in range(0, map_width, 8):
            for y in range(0, map_height, 8):
                variation = random.randint(-12, 12)
                color = (
                    max(0, min(255, base_color[0] + variation)),
                    max(0, min(255, base_color[1] + variation + random.randint(-5, 5))),
                    max(0, min(255, base_color[2] + variation))
                )
                pygame.draw.rect(self.floor_surface, color, (x, y, 8, 8))

        for _ in range(1200):
            x = random.randint(0, map_width - 1)
            y = random.randint(0, map_height - 1)
            length = random.randint(3, 8)
            color = random.choice([
                (55, 110, 45), (80, 140, 65), (65, 125, 50),
            ])
            pygame.draw.line(self.floor_surface, color,
                           (x, y), (x + random.randint(-2, 2), y - length), 1)

        for _ in range(200):
            x = random.randint(TILESIZE, map_width - TILESIZE)
            y = random.randint(TILESIZE, map_height - TILESIZE)
            flower_color = random.choice([
                (255, 220, 80), (220, 100, 100), (180, 130, 220), (255, 255, 255)
            ])
            pygame.draw.circle(self.floor_surface, flower_color, (x, y), 2)

        path_color = (130, 110, 80)
        mid_y = map_height // 2
        for x in range(TILESIZE, map_width - TILESIZE):
            for dy in range(-14, 15):
                variation = random.randint(-8, 8)
                c = (
                    max(0, min(255, path_color[0] + variation)),
                    max(0, min(255, path_color[1] + variation)),
                    max(0, min(255, path_color[2] + variation))
                )
                py = mid_y + dy
                if 0 <= py < map_height:
                    self.floor_surface.set_at((x, py), c)

        mid_x = map_width // 3
        for y in range(TILESIZE, map_height - TILESIZE):
            for dx in range(-10, 11):
                variation = random.randint(-8, 8)
                c = (
                    max(0, min(255, path_color[0] + variation)),
                    max(0, min(255, path_color[1] + variation)),
                    max(0, min(255, path_color[2] + variation))
                )
                px = mid_x + dx
                if 0 <= px < map_width:
                    self.floor_surface.set_at((px, y), c)

        self.floor_rect = self.floor_surface.get_rect(topleft=(0, 0))

    def custom_draw(self, player, shake_offset=(0, 0)):
        """Draw all sprites with Y-sort and smooth camera follow."""
        self.target_offset.x = player.rect.centerx - self.half_width
        self.target_offset.y = player.rect.centery - self.half_height

        self.offset.x += (self.target_offset.x - self.offset.x) * self.camera_lerp
        self.offset.y += (self.target_offset.y - self.offset.y) * self.camera_lerp

        draw_offset = pygame.math.Vector2(
            self.offset.x + shake_offset[0],
            self.offset.y + shake_offset[1]
        )

        # ──── View Frustum Culling ────
        # Create a camera rectangle extended slightly to prevent popping
        camera_rect = pygame.Rect(
            self.offset.x - 100,
            self.offset.y - 100,
            self.display_surface.get_width() + 200,
            self.display_surface.get_height() + 200
        )

        if self.floor_surface:
            floor_offset = self.floor_rect.topleft - draw_offset
            self.display_surface.blit(self.floor_surface, floor_offset)

        # Filter sprites: only draw if they intersect the camera view
        visible_sprites = [s for s in self.sprites() if s.rect.colliderect(camera_rect)]

        for sprite in sorted(visible_sprites, key=lambda spr: spr.rect.centery):
            z = getattr(sprite, 'z', 0)
            offset_pos = sprite.rect.topleft - draw_offset
            offset_pos.y += z 
            self.display_surface.blit(sprite.image, offset_pos)

        # ──── Lighting Effect (Night Vignette) ────
        # Assuming day_night cycle is passed or accessible, but sticking to simple radial dark overlay for now
        # We'll need to know if it's night. For now, let's just add a subtle vignette that is always there but maybe stronger at night?
        # Actually, let's just add a simple "focus" light around player
        # Create a dark surface
        # To do this properly requires the time of day from Level. 
        # Since this class doesn't know about Level easily without circle ref, we'll skip the logic here and rely on Level.draw to handle the DayNightCycle overlay which likely does this.
        # But per the plan, I wanted to "Add a radial gradient light".
        # Let's verify if `DayNightCycle` handles this.


    def get_offset(self):
        return (self.offset.x, self.offset.y)


class Level:
    """Manages the game world: map, sprites, combat, quests, house interiors."""

    def __init__(self):
        self.display_surface = pygame.display.get_surface()

        self.visible_sprites = YSortCameraGroup()
        self.obstacle_sprites = pygame.sprite.Group()
        self.item_sprites = pygame.sprite.Group()

        self.particle_emitter = ParticleEmitter()

        self.npcs = []
        self.enemies = []
        self.doors = []
        self.player = None

        self.day_night = DayNightCycle()
        self.weather = WeatherSystem()
        self.screen_effects = ScreenEffects()
        from effects import LightingSystem
        self.lighting = LightingSystem()
        self.quest_system = QuestSystem()

        self.interiors = {}
        self._setup_interiors()

        self.active_interior = None
        self.player_overworld_pos = None

        from ui import UI
        self.ui = UI()

        self.create_map()

    def _setup_interiors(self):
        """Create interior rooms from HOUSE_INTERIORS config."""
        for house_id, config in HOUSE_INTERIORS.items():
            room = InteriorRoom(
                house_id,
                npc_ids=config.get('npcs', []),
                room_size=config.get('room_size', (8, 6))
            )
            self.interiors[house_id] = room

        self._door_to_interior = {}
        self._door_counter = 0

    def create_map(self):
        """Parse WORLD_MAP and spawn everything."""
        self.visible_sprites.create_floor(WORLD_MAP)

        house_keys = list(HOUSE_INTERIORS.keys())
        door_index = 0

        for row_index, row in enumerate(WORLD_MAP):
            for col_index, col in enumerate(row):
                x = col_index * TILESIZE
                y = row_index * TILESIZE

                if col == 'x':
                    Tile((x, y), [self.obstacle_sprites], 'invisible')

                elif col == '1':
                    Tile((x, y - TILESIZE // 2),
                         [self.visible_sprites, self.obstacle_sprites], 'object')

                elif col == '2':
                    Tile((x - TILESIZE // 2, y - TILESIZE),
                         [self.visible_sprites, self.obstacle_sprites], 'structure')

                elif col == 'D':
                    if door_index < len(house_keys):
                        house_id = house_keys[door_index]
                        door = HouseDoor(
                            (x, y),
                            [self.visible_sprites],
                            house_id,
                            interior_npcs=HOUSE_INTERIORS[house_id].get('npcs', [])
                        )
                        self.doors.append(door)
                        self._door_to_interior[id(door)] = house_id
                        door_index += 1
                    else:
                        door = HouseDoor(
                            (x, y), [self.visible_sprites], 'generic'
                        )
                        self.doors.append(door)

                elif col == 'r':
                    Tile((x, y),
                         [self.visible_sprites, self.obstacle_sprites], 'rock')

                elif col == 'f':
                    Tile((x, y),
                         [self.visible_sprites, self.obstacle_sprites], 'fence')

                elif col == 'w':
                    WaterTile((x, y), [self.visible_sprites, self.obstacle_sprites])

                elif col == 'b':
                    Tile((x, y), [self.visible_sprites], 'bridge')

                elif col == 'g':
                    Tile((x, y), [self.visible_sprites], 'grass_patch')

                elif col == 'p':
                    self.player = Player(
                        (x, y),
                        [self.visible_sprites],
                        self.obstacle_sprites,
                        self.particle_emitter
                    )

                elif col in MAP_NPC_CODES:
                    npc_id = MAP_NPC_CODES[col]
                    npc = NPC(
                        (x, y),
                        [self.visible_sprites, self.obstacle_sprites],
                        self.obstacle_sprites,
                        npc_id,
                        is_indoor=False
                    )
                    self.npcs.append(npc)

                elif col == 'e':
                    enemy_type = random.choice(['skeleton', 'skeleton', 'slime'])
                    enemy = Enemy(
                        (x, y),
                        [self.visible_sprites],
                        self.obstacle_sprites,
                        enemy_type
                    )
                    self.enemies.append(enemy)

        for row_index, row in enumerate(WORLD_MAP):
            for col_index, col in enumerate(row):
                if col == '2':
                    for _ in range(3):
                        sx = col_index * TILESIZE + random.randint(-30, 30)
                        sy = row_index * TILESIZE + random.randint(-20, 20)
                        AnimatedTile((sx, sy), [self.visible_sprites])

    def enter_house(self, house_id):
        """Enter a house interior."""
        interior = self.interiors.get(house_id)
        if not interior:
            return False

        self.player_overworld_pos = (self.player.rect.x, self.player.rect.y)

        self.player.remove(self.visible_sprites)

        interior.enter(self.player)
        self.active_interior = interior
        return True

    def exit_house(self):
        """Exit back to the overworld."""
        if not self.active_interior:
            return

        self.active_interior.exit_room()
        self.active_interior = None

        if self.player_overworld_pos:
            self.player.rect.topleft = self.player_overworld_pos
            self.player.hitbox = self.player.rect.inflate(-16, -26)

        self.visible_sprites.add(self.player)

    def player_npc_interaction(self):
        """Check if player is interacting with nearby NPCs."""
        if not self.player.interacting:
            return

        if self.active_interior:
            npc = self.active_interior.get_npc_at(
                (self.player.rect.centerx, self.player.rect.centery)
            )
            if npc:
                completed = self.quest_system.on_npc_talk(npc.npc_id, self.player)
                if not completed:
                    dialog = npc.get_dialog()
                    if dialog:
                        self.ui.show_dialog(dialog, npc.get_speaker_name())
            return

        for npc in self.npcs:
            distance = pygame.math.Vector2(
                npc.rect.centerx - self.player.rect.centerx,
                npc.rect.centery - self.player.rect.centery
            ).magnitude()

            if distance < TILESIZE * 1.5:
                completed = self.quest_system.on_npc_talk(npc.npc_id, self.player)
                if not completed:
                    dialog = npc.get_dialog()
                    if dialog:
                        self.ui.show_dialog(dialog, npc.get_speaker_name())
                self.particle_emitter.emit_sparkle(
                    (npc.rect.centerx, npc.rect.top)
                )

    def player_door_interaction(self):
        """Check if player presses E near a door."""
        if not self.player.interacting:
            return None

        for door in self.doors:
            dist = pygame.math.Vector2(
                door.rect.centerx - self.player.rect.centerx,
                door.rect.centery - self.player.rect.centery
            ).magnitude()

            if dist < TILESIZE * 1.2:
                house_id = self._door_to_interior.get(id(door))
                if house_id and house_id in self.interiors:
                    return house_id

        return None

    def player_enemy_combat(self):
        """Handle combat between player and enemies."""
        if self.player.attacking:
            attack_rect = self.player.get_attack_rect()
            for enemy in self.enemies:
                if not enemy.alive:
                    continue
                if attack_rect.colliderect(enemy.rect):
                    enemy.take_damage(self.player.attack_damage)
                    self.screen_effects.add_damage_number(
                        (enemy.rect.centerx, enemy.rect.top),
                        self.player.attack_damage,
                        (255, 220, 80)
                    )
                    if not enemy.alive:
                        self.player.kills += 1
                        self.player.gain_xp(enemy.xp_reward)
                        self.quest_system.on_enemy_killed(self.player)
                        self.particle_emitter.emit_sparkle(
                            (enemy.rect.centerx, enemy.rect.centery)
                        )
                        self.particle_emitter.emit_leaves(
                            (enemy.rect.centerx, enemy.rect.centery)
                        )
                        if random.random() < 0.6:
                            spawn_item_drop(
                                (enemy.rect.centerx, enemy.rect.centery),
                                [self.visible_sprites, self.item_sprites]
                            )
                        enemy.kill()

        self.enemies = [e for e in self.enemies if e.alive]

    def player_item_pickup(self):
        """Check if player walks over any items."""
        for item in self.item_sprites:
            if self.player.rect.colliderect(item.rect):
                item.apply_effect(self.player)
                self.particle_emitter.emit_sparkle(
                    (item.rect.centerx, item.rect.centery)
                )

    def check_player_damage_flash(self):
        """Trigger screen effects when player takes damage."""
        if self.player.invincible and pygame.time.get_ticks() - self.player.invincible_time < 100:
            self.screen_effects.damage_flash()
            self.screen_effects.screen_shake(4, 8)

    def run_interior(self, dt):
        """Update and draw when player is inside a house."""
        if not self.active_interior:
            return True

        self.player.update()

        for npc in self.active_interior.npcs:
            npc.heal_nearby_player(self.player)

        self.player_npc_interaction()

        self.quest_system.update(dt, self.player)

        self.active_interior.draw(self.display_surface, self.player)

        self.ui.draw(
            (self.player.rect.centerx, self.player.rect.centery),
            WORLD_MAP,
            self.player,
            quest_system=self.quest_system
        )

        self.quest_system.draw_notification(self.display_surface)
        self.quest_system.draw_story_dialog(self.display_surface)

        return True

    def run(self, dt):
        """Update and draw the overworld level each frame."""
        if self.active_interior:
            return self.run_interior(dt)

        if not self.player.alive:
            return False

        if not self.quest_system.story_started:
            self.quest_system.start_game_intro()

        self.visible_sprites.update()
        for enemy in self.enemies:
            enemy.update_enemy(self.player)

        self.player_npc_interaction()

        house_id = self.player_door_interaction()
        if house_id:
            self.enter_house(house_id)
            return True

        self.player_enemy_combat()
        self.player_item_pickup()
        self.check_player_damage_flash()
        self.particle_emitter.update(dt)
        self.day_night.update(dt)
        self.weather.update(dt)
        self.screen_effects.update(dt)
        self.quest_system.update(dt, self.player)

        shake_offset = self.screen_effects.get_shake_offset()
        self.visible_sprites.custom_draw(self.player, shake_offset)

        offset = self.visible_sprites.get_offset()
        self.particle_emitter.draw(self.display_surface, offset)

        from support import draw_shadow
        player_screen_pos = (
            self.player.rect.centerx - offset[0],
            self.player.rect.bottom - offset[1]
        )
        # Dynamic shadow for player
        p_z = getattr(self.player, 'z', 0)
        # Shadow shrinks as player jumps higher (more negative z)
        # Scale factor: 1.0 at z=0, 0.5 at z=-100
        scale = max(0.4, 1.0 + (p_z / 200)) 
        draw_shadow(self.display_surface, player_screen_pos, width=int(40 * scale), alpha=int(80 * scale))

        for npc in self.npcs:
            npc_screen_pos = (
                npc.rect.centerx - offset[0],
                npc.rect.bottom - offset[1]
            )
            # NPCs stay on ground (z=0) so standard shadow
            draw_shadow(self.display_surface, npc_screen_pos, width=36, height=10, alpha=50)
            npc.draw_name_tag(self.display_surface, offset)
            npc.draw_quest_indicator(self.display_surface, offset)
            npc.draw_interact_prompt(self.display_surface, offset,
                                    (self.player.rect.centerx, self.player.rect.centery))
            npc.heal_nearby_player(self.player)

        for door in self.doors:
            door.draw_prompt(self.display_surface, offset,
                           (self.player.rect.centerx, self.player.rect.centery))

        for enemy in self.enemies:
            enemy.draw_health_bar(self.display_surface, offset)

        self.day_night.draw(self.display_surface)
        self.weather.draw(self.display_surface)
        self.screen_effects.draw(self.display_surface, offset)
        
        self.lighting.draw(self.display_surface, self.player.rect, offset, self.day_night.get_phase())

        self.ui.draw(
            (self.player.rect.centerx, self.player.rect.centery),
            WORLD_MAP,
            self.player,
            quest_system=self.quest_system
        )

        self.quest_system.draw_story_dialog(self.display_surface)

        return True

    def reset(self):
        """Reset the level for restart."""
        self.visible_sprites.empty()
        self.obstacle_sprites.empty()
        self.item_sprites.empty()
        self.npcs.clear()
        self.enemies.clear()
        self.doors.clear()
        self.particle_emitter = ParticleEmitter()
        self.day_night = DayNightCycle()
        self.weather = WeatherSystem()
        self.screen_effects = ScreenEffects()
        from effects import LightingSystem
        self.lighting = LightingSystem()
        self.quest_system = QuestSystem()
        self.interiors = {}
        self._setup_interiors()
        self.active_interior = None
        self.player_overworld_pos = None
        self.create_map()
