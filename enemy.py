"""
==========================================================
  BARDORA - Enemy System
  Enemies with AI, combat, and procedural sprites
==========================================================
"""

import pygame
import math
import random
from settings import TILESIZE, ENEMY_DATA


class Enemy(pygame.sprite.Sprite):
    """An enemy that patrols, chases the player, and attacks."""

    def __init__(self, pos, groups, obstacle_sprites, enemy_type='skeleton'):
        super().__init__(groups)
        self.sprite_type = 'enemy'
        self.enemy_type = enemy_type

        stats = ENEMY_DATA.get(enemy_type, ENEMY_DATA['skeleton'])
        self.health = stats['health']
        self.max_health = stats['health']
        self.damage = stats['damage']
        self.speed = stats['speed']
        self.chase_radius = stats['chase_radius']
        self.attack_radius = stats['attack_radius']
        self.xp_reward = stats['xp_reward']

        self.animations = self._generate_sprite(enemy_type, stats)
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 0.1

        self.image = self.animations['idle'][0]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-12, -20)

        self.direction = pygame.math.Vector2()
        self.obstacle_sprites = obstacle_sprites

        self.attack_cooldown = 800
        self.attack_time = 0
        self.can_attack = True

        self.hit_flash_timer = 0
        self.alive = True
        self.z = 0  # 3D Z-axis compatibility

        self.spawn_pos = pygame.math.Vector2(pos)
        self.patrol_timer = 0
        self.patrol_interval = random.randint(100, 250)
        self.patrol_duration = 0

    def _generate_sprite(self, enemy_type, stats):
        """Generate procedural enemy sprites."""
        animations = {}

        if enemy_type == 'skeleton':
            animations = self._gen_skeleton(stats)
        elif enemy_type == 'wraith':
            animations = self._gen_wraith(stats)
        else:
            animations = self._gen_slime(stats)

        return animations

    def _gen_skeleton(self, stats):
        """Generate a skeleton warrior sprite."""
        anims = {}
        c = stats['colors']

        for anim_name in ['idle', 'walk', 'attack']:
            frames = []
            for fi in range(4):
                surf = pygame.Surface((48, 56), pygame.SRCALPHA)
                w, h = 48, 56
                bob = int(math.sin(fi * math.pi / 2) * 2) if anim_name != 'idle' else 0

                pygame.draw.ellipse(surf, (0, 0, 0, 50), (10, h - 10, 28, 10))

                body_y = 20 + bob
                pygame.draw.rect(surf, c['armor'], (16, body_y, 16, 20), border_radius=3)
                for rib in range(3):
                    ry = body_y + 4 + rib * 5
                    pygame.draw.line(surf, c['bone'], (18, ry), (30, ry), 2)

                head_y = 6 + bob
                pygame.draw.circle(surf, c['bone'], (w // 2, head_y + 8), 9)
                pygame.draw.circle(surf, c['eye'], (w // 2 - 3, head_y + 7), 3)
                pygame.draw.circle(surf, c['eye'], (w // 2 + 3, head_y + 7), 3)
                pygame.draw.circle(surf, (0, 0, 0), (w // 2 - 3, head_y + 7), 1)
                pygame.draw.circle(surf, (0, 0, 0), (w // 2 + 3, head_y + 7), 1)
                pygame.draw.line(surf, (60, 60, 60), (w // 2 - 3, head_y + 13), (w // 2 + 3, head_y + 13), 1)

                leg_y = body_y + 18
                if anim_name == 'walk':
                    lo = int(math.sin(fi * math.pi / 1.5) * 4)
                    pygame.draw.rect(surf, c['bone'], (18, leg_y - lo, 5, 14 + lo), border_radius=2)
                    pygame.draw.rect(surf, c['bone'], (25, leg_y + lo, 5, 14 - lo), border_radius=2)
                else:
                    pygame.draw.rect(surf, c['bone'], (18, leg_y, 5, 14), border_radius=2)
                    pygame.draw.rect(surf, c['bone'], (25, leg_y, 5, 14), border_radius=2)

                arm_y = body_y + 4
                if anim_name == 'attack':
                    swing = int(math.sin(fi * math.pi / 2) * 10)
                    pygame.draw.rect(surf, c['bone'], (8, arm_y, 5, 14), border_radius=2)
                    pygame.draw.line(surf, (160, 160, 170), (34, arm_y - swing), (34, arm_y + 18 - swing), 3)
                    pygame.draw.line(surf, (200, 200, 210), (34, arm_y - swing - 8), (34, arm_y - swing), 2)
                else:
                    swing = int(math.sin(fi * math.pi / 2) * 2)
                    pygame.draw.rect(surf, c['bone'], (8, arm_y + swing, 5, 14), border_radius=2)
                    pygame.draw.rect(surf, c['bone'], (35, arm_y - swing, 5, 14), border_radius=2)

                frames.append(surf)
            anims[anim_name] = frames
        return anims

    def _gen_slime(self, stats):
        """Generate a slime enemy sprite."""
        anims = {}
        c = stats['colors']

        for anim_name in ['idle', 'walk', 'attack']:
            frames = []
            for fi in range(4):
                surf = pygame.Surface((48, 40), pygame.SRCALPHA)
                w, h = 48, 40

                squish = math.sin(fi * math.pi / 2) * 3
                body_w = int(30 + squish)
                body_h = int(20 - squish)
                bx = (w - body_w) // 2
                by = h - body_h - 6

                pygame.draw.ellipse(surf, (0, 0, 0, 40), (bx + 2, h - 8, body_w - 4, 8))

                pygame.draw.ellipse(surf, c['body'], (bx, by, body_w, body_h))

                hw = body_w // 2
                hh = body_h // 3
                pygame.draw.ellipse(surf, c['highlight'], (bx + 4, by + 2, hw, hh))

                eye_y = by + body_h // 3
                pygame.draw.circle(surf, (255, 255, 255), (w // 2 - 5, eye_y), 4)
                pygame.draw.circle(surf, (255, 255, 255), (w // 2 + 5, eye_y), 4)
                pygame.draw.circle(surf, c['eye'], (w // 2 - 5, eye_y), 2)
                pygame.draw.circle(surf, c['eye'], (w // 2 + 5, eye_y), 2)

                if anim_name == 'attack':
                    pygame.draw.arc(surf, c['eye'],
                                    (w // 2 - 4, eye_y + 4, 8, 6), 0, math.pi, 2)

                frames.append(surf)
            anims[anim_name] = frames
        return anims

    def _gen_wraith(self, stats):
        """Generate a ghostly wraith enemy sprite."""
        anims = {}
        c = stats['colors']

        for anim_name in ['idle', 'walk', 'attack']:
            frames = []
            for fi in range(4):
                surf = pygame.Surface((48, 60), pygame.SRCALPHA)
                w, h = 48, 60

                float_offset = int(math.sin(fi * math.pi / 2) * 4)
                body_y = 12 + float_offset

                # Ghostly trail
                trail_alpha = 40 + fi * 10
                for t in range(3):
                    ty = body_y + 30 + t * 6
                    tw = 24 - t * 4
                    trail_surf = pygame.Surface((tw, 8), pygame.SRCALPHA)
                    trail_surf.fill((*c['cloak'][:3], trail_alpha - t * 10))
                    surf.blit(trail_surf, (w // 2 - tw // 2, ty))

                # Body cloak
                cloak_points = [
                    (w // 2, body_y),
                    (w // 2 + 14, body_y + 20),
                    (w // 2 + 10, body_y + 35),
                    (w // 2, body_y + 30),
                    (w // 2 - 10, body_y + 35),
                    (w // 2 - 14, body_y + 20),
                ]
                pygame.draw.polygon(surf, (*c['cloak'][:3], 160), cloak_points)

                # Hood
                pygame.draw.circle(surf, (*c['cloak'][:3], 180), (w // 2, body_y + 6), 10)

                # Glowing eyes
                eye_glow = 180 + int(math.sin(fi * math.pi / 1.5) * 75)
                pygame.draw.circle(surf, (*c['eye'][:3], eye_glow), (w // 2 - 4, body_y + 6), 3)
                pygame.draw.circle(surf, (*c['eye'][:3], eye_glow), (w // 2 + 4, body_y + 6), 3)
                # Eye glow halo
                glow_surf = pygame.Surface((16, 8), pygame.SRCALPHA)
                pygame.draw.ellipse(glow_surf, (*c['eye'][:3], 40), (0, 0, 16, 8))
                surf.blit(glow_surf, (w // 2 - 8, body_y + 2))

                if anim_name == 'attack':
                    # Dark energy orb
                    orb_x = w // 2 + 16 if fi % 2 == 0 else w // 2 - 16
                    orb_y = body_y + 10
                    pygame.draw.circle(surf, (*c['eye'][:3], 200), (orb_x, orb_y), 5)
                    pygame.draw.circle(surf, (255, 255, 255, 100), (orb_x, orb_y), 3)

                frames.append(surf)
            anims[anim_name] = frames
        return anims

    def get_player_distance_direction(self, player):
        """Get distance and direction to the player."""
        enemy_vec = pygame.math.Vector2(self.rect.center)
        player_vec = pygame.math.Vector2(player.rect.center)
        distance = (player_vec - enemy_vec).magnitude()

        if distance > 0:
            direction = (player_vec - enemy_vec).normalize()
        else:
            direction = pygame.math.Vector2()

        return distance, direction

    def ai(self, player):
        """Enemy AI: patrol, chase, attack."""
        if not self.alive:
            return

        distance, direction = self.get_player_distance_direction(player)

        if distance <= self.attack_radius:
            self.status = 'attack'
            self.direction = pygame.math.Vector2()
            if self.can_attack:
                self.attack(player)
        elif distance <= self.chase_radius:
            self.status = 'walk'
            self.direction = direction
        else:
            self.patrol()

    def patrol(self):
        """Simple patrol behavior."""
        self.patrol_timer += 1

        if self.patrol_duration > 0:
            self.patrol_duration -= 1
            self.status = 'walk'
        else:
            self.direction = pygame.math.Vector2()
            self.status = 'idle'

        if self.patrol_timer >= self.patrol_interval:
            self.patrol_timer = 0
            self.patrol_interval = random.randint(100, 250)
            self.direction.x = random.choice([-1, 0, 1])
            self.direction.y = random.choice([-1, 0, 1])
            self.patrol_duration = random.randint(30, 80)

    def attack(self, player):
        """Attack the player."""
        current_time = pygame.time.get_ticks()
        if current_time - self.attack_time > self.attack_cooldown:
            self.attack_time = current_time
            player.take_damage(self.damage)

    def take_damage(self, amount):
        """Take damage with flash effect."""
        self.health -= amount
        self.hit_flash_timer = 8
        if self.health <= 0:
            self.health = 0
            self.alive = False

    def move(self):
        """Move the enemy with collision."""
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()

        self.hitbox.x += self.direction.x * self.speed
        self._collision('horizontal')
        self.hitbox.y += self.direction.y * self.speed
        self._collision('vertical')
        self.rect.center = self.hitbox.center

    def _collision(self, direction):
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.hitbox.colliderect(self.hitbox) and sprite != self:
                    if self.direction.x > 0:
                        self.hitbox.right = sprite.hitbox.left
                    if self.direction.x < 0:
                        self.hitbox.left = sprite.hitbox.right
                    self.direction.x = 0

        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.hitbox.colliderect(self.hitbox) and sprite != self:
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

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1
            flash_surf = self.image.copy()
            flash_surf.fill((255, 255, 255, 120), special_flags=pygame.BLEND_RGBA_ADD)
            self.image = flash_surf

    def draw_health_bar(self, surface, offset):
        """Draw a small health bar above the enemy."""
        if not self.alive or self.health >= self.max_health:
            return

        bar_width = 36
        bar_height = 5
        screen_x = self.rect.centerx - offset[0] - bar_width // 2
        screen_y = self.rect.top - offset[1] - 10

        bg_rect = pygame.Rect(screen_x, screen_y, bar_width, bar_height)
        pygame.draw.rect(surface, (40, 40, 40), bg_rect, border_radius=2)

        fill_width = int(bar_width * (self.health / self.max_health))
        if fill_width > 0:
            fill_rect = pygame.Rect(screen_x, screen_y, fill_width, bar_height)
            color = (220, 50, 50) if self.health < self.max_health * 0.3 else (220, 160, 40)
            pygame.draw.rect(surface, color, fill_rect, border_radius=2)

        pygame.draw.rect(surface, (80, 80, 80), bg_rect, 1, border_radius=2)

    def update_enemy(self, player):
        """Update called from Level (not the standard sprite update)."""
        if not self.alive:
            return
        self.ai(player)
        self.move()
        self.animate()
