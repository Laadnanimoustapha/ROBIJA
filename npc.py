"""
==========================================================
  BARDORA - NPC System
  Named story characters, house NPCs, dialog trees, quests
==========================================================
"""

import pygame
import math
import random
from settings import TILESIZE
from tile import Tile


# ──── Named Story NPCs ────
# Each NPC has a unique ID, name, role, and story-driven dialog.
# Some live inside houses (is_indoor=True), others wander the world.

STORY_NPCS = {
    'elder_aldric': {
        'name': 'Elder Aldric',
        'role': 'Village Elder',
        'robe_color': (100, 60, 140),
        'skin_color': (215, 185, 145),
        'has_beard': True,
        'has_staff': True,
        'has_quest': True,
        'idle_dialog': [
            "The ancient texts speak of a Shadow Crystal...",
            "Our village has stood for a hundred generations.",
            "I sense a darkness growing in the ruins.",
            "Be careful out there, hero.",
        ],
    },
    'grida': {
        'name': 'Grida',
        'role': 'Blacksmith',
        'robe_color': (140, 80, 40),
        'skin_color': (190, 150, 120),
        'has_beard': False,
        'has_staff': False,
        'has_quest': True,
        'has_apron': True,
        'idle_dialog': [
            "Steel and fire — that's my trade!",
            "The monsters' bones make poor metal...",
            "I've sharpened many blades in my time.",
            "You remind me of myself when I was young.",
        ],
    },
    'mara': {
        'name': 'Mara',
        'role': 'Sage',
        'robe_color': (60, 100, 160),
        'skin_color': (230, 200, 160),
        'has_beard': False,
        'has_staff': True,
        'has_quest': True,
        'idle_dialog': [
            "The stars whisper of change...",
            "I study the arcane energies of this land.",
            "The Shadow Crystal is unlike anything I've seen.",
            "Balance must be restored to Bardora.",
        ],
    },
    'healer_lena': {
        'name': 'Lena',
        'role': 'Healer',
        'robe_color': (200, 200, 220),
        'skin_color': (235, 200, 170),
        'has_beard': False,
        'has_staff': False,
        'has_quest': False,
        'idle_dialog': [
            "I can sense your wounds... rest here awhile.",
            "Herbs from the forest make the best poultices.",
            "Not all battles are won with swords.",
            "Take care of yourself, adventurer.",
        ],
        'heals_player': True,
    },
    'guard_rowan': {
        'name': 'Rowan',
        'role': 'Village Guard',
        'robe_color': (80, 80, 100),
        'skin_color': (210, 170, 140),
        'has_beard': True,
        'has_staff': False,
        'has_quest': False,
        'has_helmet': True,
        'idle_dialog': [
            "I guard this village with my life!",
            "The creatures grow bolder each night...",
            "Stay alert — they come from the north.",
            "I wish I could join you on your quest.",
        ],
    },
    'merchant_hassan': {
        'name': 'Hassan',
        'role': 'Merchant',
        'robe_color': (180, 140, 60),
        'skin_color': (200, 160, 130),
        'has_beard': True,
        'has_staff': False,
        'has_quest': False,
        'idle_dialog': [
            "Finest goods in all of Bardora!",
            "I've traveled many lands before settling here.",
            "Coins are hard to come by these days.",
            "Perhaps after this darkness lifts, trade will improve.",
        ],
    },
}

# Map codes to NPC IDs for map placement:
#   'n'  -> random villager (elder_aldric, guard_rowan, etc.)
#   'q'  -> quest NPC
#   'A'  -> Elder Aldric specifically (in house)
#   'G'  -> Grida (in house)
#   'M'  -> Mara (near lake)
#   'L'  -> Lena (healer, in house)
#   'H'  -> Hassan (merchant)
#   'R'  -> Rowan (guard)

MAP_NPC_CODES = {
    'A': 'elder_aldric',
    'G': 'grida',
    'M': 'mara',
    'L': 'healer_lena',
    'H': 'merchant_hassan',
    'R': 'guard_rowan',
}


class NPC(pygame.sprite.Sprite):
    """A named story NPC with unique appearance and dialog."""

    def __init__(self, pos, groups, obstacle_sprites, npc_id='elder_aldric', is_indoor=False):
        super().__init__(groups)
        self.sprite_type = 'npc'
        self.npc_id = npc_id
        self.is_indoor = is_indoor

        npc_data = STORY_NPCS.get(npc_id, STORY_NPCS['elder_aldric'])

        self.npc_name = npc_data['name']
        self.npc_role = npc_data['role']
        self.robe_color = npc_data['robe_color']
        self.skin_color = npc_data.get('skin_color', (230, 190, 150))
        self.has_beard = npc_data.get('has_beard', False)
        self.has_staff = npc_data.get('has_staff', False)
        self.has_quest = npc_data.get('has_quest', False)
        self.has_apron = npc_data.get('has_apron', False)
        self.has_helmet = npc_data.get('has_helmet', False)
        self.heals_player = npc_data.get('heals_player', False)
        self.dialog_lines = npc_data.get('idle_dialog', ["..."])

        self.animations = self._generate_npc_sprite()
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 0.08

        self.image = self.animations['idle'][0]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-12, -20)

        self.direction = pygame.math.Vector2()
        self.speed = 1.2 if not is_indoor else 0.5
        self.obstacle_sprites = obstacle_sprites

        self.wander_timer = 0
        self.wander_interval = random.randint(120, 300)
        self.wander_duration = 0

        self.current_dialog = 0
        self.showing_dialog = False
        self.dialog_timer = 0
        self.talk_cooldown = 0

        self.quest_indicator_phase = random.uniform(0, math.pi * 2)
        self.name_tag_visible = True

        self.face_player_when_talking = True
        self._facing = 'down'

    def _generate_npc_sprite(self):
        """Generate unique NPC sprite based on story character data."""
        animations = {}
        robe = self.robe_color
        skin = self.skin_color

        frames = []
        for frame_i in range(4):
            surf = pygame.Surface((48, 56), pygame.SRCALPHA)
            w, h = 48, 56
            bob = int(math.sin(frame_i * math.pi / 2) * 1)

            pygame.draw.ellipse(surf, (0, 0, 0, 50), (8, h - 10, 32, 10))

            body_y = 20 + bob
            pygame.draw.rect(surf, robe, (12, body_y, 24, 26), border_radius=5)
            pygame.draw.polygon(surf, robe, [
                (10, body_y + 18), (38, body_y + 18),
                (40, h - 8), (8, h - 8)
            ])

            trim = tuple(min(255, c + 50) for c in robe)
            pygame.draw.line(surf, trim, (10, body_y + 18), (38, body_y + 18), 2)

            dark_robe = tuple(max(0, c - 25) for c in robe)
            pygame.draw.line(surf, dark_robe, (w // 2, body_y + 2), (w // 2, h - 8), 1)

            if self.has_apron:
                pygame.draw.rect(surf, (180, 160, 130), (14, body_y + 6, 20, 18), border_radius=2)
                pygame.draw.rect(surf, (160, 140, 110), (14, body_y + 6, 20, 18), 1, border_radius=2)

            head_y = 6 + bob
            pygame.draw.circle(surf, skin, (w // 2, head_y + 8), 10)

            pygame.draw.circle(surf, (45, 35, 25), (w // 2 - 3, head_y + 8), 2)
            pygame.draw.circle(surf, (45, 35, 25), (w // 2 + 3, head_y + 8), 2)
            pygame.draw.circle(surf, (255, 255, 255), (w // 2 - 3, head_y + 7), 1)
            pygame.draw.circle(surf, (255, 255, 255), (w // 2 + 3, head_y + 7), 1)

            mouth_y = head_y + 13
            pygame.draw.arc(surf, (45, 35, 25),
                           (w // 2 - 3, mouth_y - 2, 6, 4), math.pi, 2 * math.pi, 1)

            hair_color = random.choice([(80, 60, 40), (50, 40, 30), (160, 130, 80), (200, 190, 170)])
            hair_color = (80, 60, 40) if self.npc_id in ('elder_aldric', 'guard_rowan') else \
                         (160, 130, 80) if self.npc_id == 'grida' else \
                         (40, 30, 60) if self.npc_id == 'mara' else \
                         (200, 180, 140) if self.npc_id == 'healer_lena' else (100, 80, 50)

            pygame.draw.arc(surf, hair_color,
                           (w // 2 - 11, head_y - 5, 22, 18), 0, math.pi, 4)

            if self.has_beard:
                beard_color = tuple(max(0, c - 10) for c in hair_color)
                pygame.draw.ellipse(surf, beard_color,
                                   (w // 2 - 5, head_y + 12, 10, 8))

            if self.has_helmet:
                pygame.draw.arc(surf, (140, 140, 150),
                               (w // 2 - 12, head_y - 7, 24, 16), 0, math.pi, 5)
                pygame.draw.rect(surf, (160, 160, 170),
                                (w // 2 - 13, head_y + 1, 26, 3))

            if self.has_staff:
                staff_x = 38 + (frame_i % 2)
                pygame.draw.line(surf, (120, 90, 50),
                                (staff_x, body_y - 6), (staff_x, h - 4), 2)
                pygame.draw.circle(surf, (100, 180, 220),
                                  (staff_x, body_y - 8), 4)
                pygame.draw.circle(surf, (150, 210, 255),
                                  (staff_x, body_y - 8), 2)

            frames.append(surf)

        animations['idle'] = frames
        animations['walk'] = frames
        return animations

    def get_dialog(self):
        """Get the next idle dialog line."""
        if self.talk_cooldown > 0:
            return None
        line = self.dialog_lines[self.current_dialog]
        self.current_dialog = (self.current_dialog + 1) % len(self.dialog_lines)
        self.showing_dialog = True
        self.dialog_timer = 200
        self.talk_cooldown = 60
        return line

    def get_speaker_name(self):
        """Get formatted name with role."""
        return f"{self.npc_name} ({self.npc_role})"

    def heal_nearby_player(self, player):
        """Healer NPCs slowly restore player health when close."""
        if not self.heals_player:
            return
        dist = pygame.math.Vector2(
            player.rect.centerx - self.rect.centerx,
            player.rect.centery - self.rect.centery
        ).magnitude()
        if dist < TILESIZE * 2 and player.health < player.max_health:
            player.health = min(player.max_health, player.health + 0.1)

    def ai_wander(self):
        """Simple wandering AI (less movement if indoor)."""
        self.wander_timer += 1

        if self.wander_duration > 0:
            self.wander_duration -= 1
            self.status = 'walk'
            if self.direction.magnitude() != 0:
                self.direction = self.direction.normalize()
            self.hitbox.x += self.direction.x * self.speed
            self._collision('horizontal')
            self.hitbox.y += self.direction.y * self.speed
            self._collision('vertical')
            self.rect.center = self.hitbox.center
        else:
            self.direction.x = 0
            self.direction.y = 0
            self.status = 'idle'

        if self.wander_timer >= self.wander_interval:
            self.wander_timer = 0
            self.wander_interval = random.randint(
                200, 500) if self.is_indoor else random.randint(120, 300)
            self.direction.x = random.choice([-1, 0, 1])
            self.direction.y = random.choice([-1, 0, 1])
            self.wander_duration = random.randint(20, 60) if self.is_indoor else random.randint(30, 90)

    def _collision(self, direction):
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if hasattr(sprite, 'hitbox') and sprite.hitbox.colliderect(self.hitbox) and sprite != self:
                    if self.direction.x > 0:
                        self.hitbox.right = sprite.hitbox.left
                    if self.direction.x < 0:
                        self.hitbox.left = sprite.hitbox.right
                    self.direction.x = 0

        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if hasattr(sprite, 'hitbox') and sprite.hitbox.colliderect(self.hitbox) and sprite != self:
                    if self.direction.y > 0:
                        self.hitbox.bottom = sprite.hitbox.top
                    if self.direction.y < 0:
                        self.hitbox.top = sprite.hitbox.bottom
                    self.direction.y = 0

    def animate(self):
        animation = self.animations.get(self.status, self.animations['idle'])
        self.frame_index += self.animation_speed
        if self.frame_index >= len(animation):
            self.frame_index = 0
        self.image = animation[int(self.frame_index)]

    def draw_name_tag(self, surface, offset):
        """Draw floating name above NPC."""
        sx = self.rect.centerx - offset[0]
        sy = self.rect.top - offset[1] - 14

        font = pygame.font.Font(None, 20)
        name_surf = font.render(self.npc_name, True, (220, 220, 200))
        nw = name_surf.get_width()

        bg = pygame.Surface((nw + 8, 18), pygame.SRCALPHA)
        pygame.draw.rect(bg, (10, 10, 25, 150), (0, 0, nw + 8, 18), border_radius=4)
        bg.blit(name_surf, (4, 1))
        surface.blit(bg, (sx - nw // 2 - 4, sy))

    def draw_quest_indicator(self, surface, offset):
        """Draw a '!' or '?' marker above quest-relevant NPCs."""
        if not self.has_quest:
            return

        bob = math.sin(pygame.time.get_ticks() * 0.005 + self.quest_indicator_phase) * 4
        sx = self.rect.centerx - offset[0]
        sy = self.rect.top - offset[1] - 32 + int(bob)

        bg_surf = pygame.Surface((18, 22), pygame.SRCALPHA)
        pygame.draw.rect(bg_surf, (220, 180, 40, 220), (0, 0, 18, 22), border_radius=4)
        pygame.draw.rect(bg_surf, (255, 220, 80), (0, 0, 18, 22), 2, border_radius=4)
        font = pygame.font.Font(None, 24)
        text = font.render("!", True, (40, 20, 0))
        bg_surf.blit(text, (5, 1))
        surface.blit(bg_surf, (sx - 9, sy))

    def draw_interact_prompt(self, surface, offset, player_pos):
        """Draw [E] prompt when player is near."""
        dist = math.sqrt(
            (self.rect.centerx - player_pos[0]) ** 2 +
            (self.rect.centery - player_pos[1]) ** 2
        )
        if dist > TILESIZE * 1.5:
            return

        sx = self.rect.centerx - offset[0]
        sy = self.rect.top - offset[1] - 48

        pulse = abs(math.sin(pygame.time.get_ticks() / 400)) * 0.5 + 0.5
        alpha = int(200 * pulse)

        font = pygame.font.Font(None, 20)
        text = font.render("[E] Talk", True, (255, 240, 200))
        tw = text.get_width()

        bg = pygame.Surface((tw + 10, 20), pygame.SRCALPHA)
        pygame.draw.rect(bg, (30, 25, 50, alpha), (0, 0, tw + 10, 20), border_radius=5)
        text.set_alpha(alpha)
        bg.blit(text, (5, 2))
        surface.blit(bg, (sx - tw // 2 - 5, sy))

    def update_dialog(self):
        if self.showing_dialog:
            self.dialog_timer -= 1
            if self.dialog_timer <= 0:
                self.showing_dialog = False
        if self.talk_cooldown > 0:
            self.talk_cooldown -= 1

    def update(self):
        self.ai_wander()
        self.animate()
        self.update_dialog()


class HouseDoor(pygame.sprite.Sprite):
    """An interactive door on a house that triggers interior entry."""

    def __init__(self, pos, groups, house_id, interior_npcs=None):
        super().__init__(groups)
        self.sprite_type = 'door'
        self.house_id = house_id
        self.interior_npcs = interior_npcs or []

        self.image = self._generate_door()
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-8, -10)

        self.is_open = False
        self.interact_cooldown = 0
        self.glow_phase = random.uniform(0, math.pi * 2)

    def _generate_door(self):
        """Generate a door sprite."""
        surf = pygame.Surface((28, 40), pygame.SRCALPHA)

        pygame.draw.rect(surf, (100, 70, 40), (0, 0, 28, 40), border_radius=3)
        pygame.draw.rect(surf, (80, 55, 30), (0, 0, 28, 40), 2, border_radius=3)

        pygame.draw.rect(surf, (60, 45, 25), (2, 2, 11, 16))
        pygame.draw.rect(surf, (60, 45, 25), (15, 2, 11, 16))
        pygame.draw.rect(surf, (60, 45, 25), (2, 20, 11, 16))
        pygame.draw.rect(surf, (60, 45, 25), (15, 20, 11, 16))

        pygame.draw.rect(surf, (70, 55, 35), (2, 2, 11, 16), 1)
        pygame.draw.rect(surf, (70, 55, 35), (15, 2, 11, 16), 1)
        pygame.draw.rect(surf, (70, 55, 35), (2, 20, 11, 16), 1)
        pygame.draw.rect(surf, (70, 55, 35), (15, 20, 11, 16), 1)

        pygame.draw.circle(surf, (200, 180, 80), (22, 22), 3)
        pygame.draw.circle(surf, (255, 220, 100), (22, 22), 1)

        return surf

    def draw_prompt(self, surface, offset, player_pos):
        """Draw [E] Enter prompt."""
        dist = math.sqrt(
            (self.rect.centerx - player_pos[0]) ** 2 +
            (self.rect.centery - player_pos[1]) ** 2
        )
        if dist > TILESIZE * 1.2:
            return

        if self.interact_cooldown > 0:
            self.interact_cooldown -= 1
            return

        sx = self.rect.centerx - offset[0]
        sy = self.rect.top - offset[1] - 30

        glow = abs(math.sin(pygame.time.get_ticks() / 350 + self.glow_phase))
        alpha = int(160 + 95 * glow)

        font = pygame.font.Font(None, 20)
        text = font.render("[E] Enter", True, (255, 240, 180))
        tw = text.get_width()

        bg = pygame.Surface((tw + 10, 20), pygame.SRCALPHA)
        pygame.draw.rect(bg, (40, 30, 15, alpha), (0, 0, tw + 10, 20), border_radius=5)
        pygame.draw.rect(bg, (200, 170, 80, alpha), (0, 0, tw + 10, 20), 1, border_radius=5)
        text.set_alpha(alpha)
        bg.blit(text, (5, 2))
        surface.blit(bg, (sx - tw // 2 - 5, sy))

    def update(self):
        pass


class InteriorRoom:
    """Manages the interior of a house — NPCs inside, furniture, and interactions."""

    def __init__(self, house_id, npc_ids=None, room_size=(8, 6)):
        self.house_id = house_id
        self.npc_ids = npc_ids or []
        self.room_width, self.room_height = room_size

        self.npcs = []
        self.visible_sprites = pygame.sprite.Group()
        self.obstacle_sprites = pygame.sprite.Group()

        self.active = False
        self.floor_surface = None
        self.created = False

    def create(self):
        """Generate the interior layout."""
        if self.created:
            return

        w = self.room_width * TILESIZE
        h = self.room_height * TILESIZE

        self.floor_surface = pygame.Surface((w, h))
        wood_base = (140, 110, 70)
        for x in range(0, w, TILESIZE):
            for y in range(0, h, TILESIZE):
                variation = random.randint(-10, 10)
                color = (
                    max(0, min(255, wood_base[0] + variation)),
                    max(0, min(255, wood_base[1] + variation)),
                    max(0, min(255, wood_base[2] + variation))
                )
                pygame.draw.rect(self.floor_surface, color, (x, y, TILESIZE, TILESIZE))
                pygame.draw.rect(self.floor_surface, (120, 90, 55), (x, y, TILESIZE, TILESIZE), 1)

        for x in range(w):
            Tile((x * 0 + 0, 0), [self.obstacle_sprites], 'invisible')

        for col in range(self.room_width):
            for row in [0, self.room_height - 1]:
                wall_tile = Tile(
                    (col * TILESIZE, row * TILESIZE),
                    [self.visible_sprites, self.obstacle_sprites],
                    'wall'
                )
            for row in range(self.room_height):
                if col in (0, self.room_width - 1):
                    Tile(
                        (col * TILESIZE, row * TILESIZE),
                        [self.visible_sprites, self.obstacle_sprites],
                        'wall'
                    )

        self._add_furniture(w, h)

        for i, npc_id in enumerate(self.npc_ids):
            nx = TILESIZE * 2 + i * TILESIZE * 2
            ny = TILESIZE * 2
            npc = NPC(
                (nx, ny),
                [self.visible_sprites],
                self.obstacle_sprites,
                npc_id,
                is_indoor=True
            )
            self.npcs.append(npc)

        self.created = True

    def _add_furniture(self, w, h):
        """Add procedural furniture sprites."""
        table_x = w // 2 - TILESIZE // 2
        table_y = h // 2
        table_surf = pygame.Surface((TILESIZE, TILESIZE // 2), pygame.SRCALPHA)
        pygame.draw.rect(table_surf, (120, 85, 50), (0, 0, TILESIZE, TILESIZE // 2), border_radius=4)
        pygame.draw.rect(table_surf, (100, 70, 40), (0, 0, TILESIZE, TILESIZE // 2), 2, border_radius=4)
        pygame.draw.rect(table_surf, (90, 60, 35), (4, TILESIZE // 2 - 6, 6, 6))
        pygame.draw.rect(table_surf, (90, 60, 35), (TILESIZE - 10, TILESIZE // 2 - 6, 6, 6))

        table_sprite = pygame.sprite.Sprite()
        table_sprite.image = table_surf
        table_sprite.rect = table_surf.get_rect(topleft=(table_x, table_y))
        table_sprite.hitbox = table_sprite.rect.inflate(-4, -4)
        self.visible_sprites.add(table_sprite)
        self.obstacle_sprites.add(table_sprite)

        candle_surf = pygame.Surface((10, 16), pygame.SRCALPHA)
        pygame.draw.rect(candle_surf, (230, 220, 180), (3, 6, 4, 10))
        pygame.draw.circle(candle_surf, (255, 200, 50), (5, 5), 4)
        pygame.draw.circle(candle_surf, (255, 255, 150), (5, 4), 2)
        candle_sprite = pygame.sprite.Sprite()
        candle_sprite.image = candle_surf
        candle_sprite.rect = candle_surf.get_rect(topleft=(table_x + 20, table_y - 10))
        candle_sprite.hitbox = candle_sprite.rect
        self.visible_sprites.add(candle_sprite)

    def enter(self, player):
        """Enter this interior room."""
        self.create()
        self.active = True

        player.rect.topleft = (
            TILESIZE * (self.room_width // 2),
            TILESIZE * (self.room_height - 2)
        )
        player.hitbox = player.rect.inflate(-16, -26)

    def exit_room(self):
        """Leave the room."""
        self.active = False

    def get_npc_at(self, player_pos, interact_radius=None):
        """Find the nearest NPC to the player for interaction."""
        radius = interact_radius or TILESIZE * 1.5
        nearest = None
        nearest_dist = radius

        for npc in self.npcs:
            dist = math.sqrt(
                (npc.rect.centerx - player_pos[0]) ** 2 +
                (npc.rect.centery - player_pos[1]) ** 2
            )
            if dist < nearest_dist:
                nearest = npc
                nearest_dist = dist

        return nearest

    def draw(self, surface, player, camera_offset=(0, 0)):
        """Draw the interior room."""
        if not self.active:
            return

        if self.floor_surface:
            surface.blit(self.floor_surface, (0, 0))

        self.visible_sprites.update()
        for npc in self.npcs:
            npc.update()

        all_sprites = list(self.visible_sprites) + [player]
        for sprite in sorted(all_sprites, key=lambda s: s.rect.centery):
            surface.blit(sprite.image, sprite.rect.topleft)

        for npc in self.npcs:
            npc.draw_name_tag(surface, (0, 0))
            npc.draw_interact_prompt(surface, (0, 0),
                                    (player.rect.centerx, player.rect.centery))

        exit_font = pygame.font.Font(None, 22)
        exit_text = exit_font.render("[ESC] Leave House", True, (200, 180, 140))
        surface.blit(exit_text, (surface.get_width() // 2 - exit_text.get_width() // 2,
                                 surface.get_height() - 30))

        room_label_font = pygame.font.Font(None, 28)
        house_names = {
            'elder_house': "Elder Aldric's House",
            'blacksmith': "Grida's Workshop",
            'healer_house': "Lena's Healing Hut",
        }
        label = house_names.get(self.house_id, "Interior")
        label_surf = room_label_font.render(label, True, (220, 200, 160))
        bg = pygame.Surface((label_surf.get_width() + 16, 30), pygame.SRCALPHA)
        pygame.draw.rect(bg, (20, 15, 35, 180), (0, 0, bg.get_width(), 30), border_radius=6)
        bg.blit(label_surf, (8, 4))
        surface.blit(bg, (surface.get_width() // 2 - bg.get_width() // 2, 10))
