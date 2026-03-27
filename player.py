"""
==========================================================
  BARDORA - Player Character
  Movement, combat, sprint, and animation
==========================================================
"""

import pygame
import math
from settings import (
    PLAYER_SPEED, PLAYER_SPRINT_SPEED, TILESIZE,
    PLAYER_MAX_HEALTH, PLAYER_MAX_ENERGY,
    PLAYER_ATTACK_DAMAGE, PLAYER_ATTACK_COOLDOWN,
    PLAYER_ENERGY_DRAIN, PLAYER_ENERGY_REGEN,
    PLAYER_INVINCIBILITY_DURATION
)


class Player(pygame.sprite.Sprite):
    """The main player character with movement, combat, animation, and collision."""

    def __init__(self, pos, groups, obstacle_sprites, particle_emitter=None):
        super().__init__(groups)
        self.sprite_type = 'player'

        self.animations = self._generate_animations()
        self.status = 'down'
        self.frame_index = 0
        self.animation_speed = 0.15

        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-16, -26)

        self.direction = pygame.math.Vector2()
        self.speed = PLAYER_SPEED
        self.obstacle_sprites = obstacle_sprites

        self.particle_emitter = particle_emitter
        self.walk_dust_timer = 0

        self.interacting = False
        self.interact_cooldown = 300
        self.interact_time = 0

        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.energy = PLAYER_MAX_ENERGY
        self.max_energy = PLAYER_MAX_ENERGY

        self.attacking = False
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        self.attack_time = 0
        self.attack_damage = PLAYER_ATTACK_DAMAGE

        self.sprinting = False

        self.invincible = False
        self.invincible_time = 0
        self.invincible_duration = PLAYER_INVINCIBILITY_DURATION
        self.flash_timer = 0

        self.alive = True
        self.xp = 0
        self.level = 1
        self.coins = 0
        self.kills = 0
        self.xp_to_next = 50

        self.inventory = []

        # 3D Physics (Z-Axis)
        self.z = 0
        self.z_vel = 0

        # Dash Mechanic
        self.dashing = False
        self.dash_timer = 0
        self.dash_time = 0
        self.dash_direction = pygame.math.Vector2()

        # Combo Counter
        self.combo = 0
        self.combo_timer = 0
        self.combo_decay = 90  # frames until combo resets

        # Level-up flash
        self.levelup_flash = 0

    def _generate_animations(self):
        """Generate character sprites procedurally for all directions."""
        animations = {}
        directions = {
            'down': (0, 1), 'up': (0, -1), 'left': (-1, 0), 'right': (1, 0),
            'down_idle': (0, 0), 'up_idle': (0, 0), 'left_idle': (0, 0), 'right_idle': (0, 0),
            'down_attack': (0, 1), 'up_attack': (0, -1), 'left_attack': (-1, 0), 'right_attack': (1, 0),
            'down_jump': (0, 1), 'up_jump': (0, -1), 'left_jump': (-1, 0), 'right_jump': (1, 0),
        }

        body_color = (60, 130, 200)
        skin_color = (240, 200, 160)
        hair_color = (80, 50, 30)
        boot_color = (100, 70, 40)
        cape_color = (140, 50, 50)
        sword_color = (190, 195, 200)
        sword_handle = (120, 80, 40)

        for direction_name in directions:
            frames = []
            # Reuse existing generation logic (simplified for jump just causing static frame or use walk)
            # For brevity in this edit, we assume jump uses same frames as move/idle but offset by Z in render
            # ... (Animation generation code matches existing) ... 
            # Note: To avoid re-writing 100 lines of animation code, we rely on the existing loop.
            # The 'directions' dictionary key expansion above ensures we have keys for 'jump' states if needed.
            # But the rendering loop below iterates 'directions'.
            
            # COPY OF ANIMATION GENERATION TO ENSURE IT WORKS (Abbreviated where identical)
            for frame_i in range(4):
                surf = pygame.Surface((48, 56), pygame.SRCALPHA)
                w, h = 48, 56

                bob = int(math.sin(frame_i * math.pi / 2) * 2)
                base_dir = direction_name.replace('_idle', '').replace('_attack', '').replace('_jump', '')
                is_attack = '_attack' in direction_name
                is_jump = '_jump' in direction_name
                
                if is_jump: bob = 0 # No bobbing while airborn

                pygame.draw.ellipse(surf, (0, 0, 0, 60), (8, h - 10, 32, 10))

                body_y = 18 + bob
                pygame.draw.rect(surf, body_color, (14, body_y, 20, 22), border_radius=4)

                if base_dir == 'up':
                    pygame.draw.rect(surf, cape_color, (12, body_y + 2, 24, 18), border_radius=3)

                belt_y = body_y + 16
                pygame.draw.rect(surf, (80, 60, 30), (14, belt_y, 20, 3))
                pygame.draw.rect(surf, (200, 180, 60), (22, belt_y - 1, 5, 5), border_radius=1)

                head_y = 4 + bob
                pygame.draw.circle(surf, skin_color, (w // 2, head_y + 8), 10)

                if base_dir == 'down':
                    pygame.draw.arc(surf, hair_color, (w // 2 - 10, head_y - 2, 20, 16), 0, math.pi, 4)
                elif base_dir == 'up':
                    pygame.draw.circle(surf, hair_color, (w // 2, head_y + 6), 11)
                elif base_dir == 'left':
                    pygame.draw.circle(surf, hair_color, (w // 2 + 2, head_y + 6), 11)
                    pygame.draw.circle(surf, skin_color, (w // 2 - 4, head_y + 8), 8)
                elif base_dir == 'right':
                    pygame.draw.circle(surf, hair_color, (w // 2 - 2, head_y + 6), 11)
                    pygame.draw.circle(surf, skin_color, (w // 2 + 4, head_y + 8), 8)

                if base_dir == 'down':
                    pygame.draw.circle(surf, (40, 40, 40), (w // 2 - 4, head_y + 8), 2)
                    pygame.draw.circle(surf, (40, 40, 40), (w // 2 + 4, head_y + 8), 2)
                elif base_dir == 'left':
                    pygame.draw.circle(surf, (40, 40, 40), (w // 2 - 6, head_y + 7), 2)
                elif base_dir == 'right':
                    pygame.draw.circle(surf, (40, 40, 40), (w // 2 + 6, head_y + 7), 2)

                leg_y = body_y + 20
                if '_idle' in direction_name or '_attack' in direction_name or is_jump or frame_i == 0:
                    pygame.draw.rect(surf, boot_color, (16, leg_y, 7, 12), border_radius=2)
                    pygame.draw.rect(surf, boot_color, (25, leg_y, 7, 12), border_radius=2)
                else:
                    leg_offset = int(math.sin(frame_i * math.pi / 1.5) * 4)
                    pygame.draw.rect(surf, boot_color, (16, leg_y - leg_offset, 7, 12 + leg_offset), border_radius=2)
                    pygame.draw.rect(surf, boot_color, (25, leg_y + leg_offset, 7, 12 - leg_offset), border_radius=2)

                arm_y = body_y + 4

                if is_attack:
                    swing_angle = frame_i * math.pi / 3
                    if base_dir in ('down', 'right'):
                        pygame.draw.rect(surf, skin_color, (8, arm_y, 6, 14), border_radius=3)
                        sword_swing = int(math.sin(swing_angle) * 12)
                        sword_x = 36
                        sword_y = arm_y - sword_swing
                        pygame.draw.rect(surf, sword_handle, (sword_x, arm_y, 4, 8), border_radius=1)
                        pygame.draw.line(surf, sword_color, (sword_x + 2, sword_y - 6), (sword_x + 2, arm_y), 3)
                        pygame.draw.circle(surf, (220, 220, 240), (sword_x + 2, sword_y - 8), 2)
                    elif base_dir in ('up', 'left'):
                        pygame.draw.rect(surf, skin_color, (34, arm_y, 6, 14), border_radius=3)
                        sword_swing = int(math.sin(swing_angle) * 12)
                        sword_x = 6
                        sword_y = arm_y - sword_swing
                        pygame.draw.rect(surf, sword_handle, (sword_x, arm_y, 4, 8), border_radius=1)
                        pygame.draw.line(surf, sword_color, (sword_x + 2, sword_y - 6), (sword_x + 2, arm_y), 3)
                        pygame.draw.circle(surf, (220, 220, 240), (sword_x + 2, sword_y - 8), 2)
                else:
                    # Raise arms when jumping
                    arm_swing = int(math.sin(frame_i * math.pi / 2) * 3) if ('_idle' not in direction_name and not is_jump) else 0
                    if is_jump: arm_swing = -4 # Arms up
                    pygame.draw.rect(surf, skin_color, (8, arm_y + arm_swing, 6, 14), border_radius=3)
                    pygame.draw.rect(surf, skin_color, (34, arm_y - arm_swing, 6, 14), border_radius=3)

                frames.append(surf)
            animations[direction_name] = frames

        return animations

    def input(self):
        """Handle keyboard input for movement, combat, and sprint."""
        if not self.alive:
            return

        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.direction.y = -1
            self.status = 'up'
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.direction.y = 1
            self.status = 'down'
        else:
            self.direction.y = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.direction.x = -1
            self.status = 'left'
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.direction.x = 1
            self.status = 'right'
        else:
            self.direction.x = 0

        # Jumping (SPACE) - New 3D Mechanic
        if keys[pygame.K_SPACE]:
            if self.z == 0: # Only jump if on ground
                self.z_vel = -14 # JUMP_STRENGTH
                self.status = self.status.replace('_idle', '').replace('_attack', '') + '_jump'
        
        # Interact (E)
        if keys[pygame.K_e] or keys[pygame.K_RETURN]:
            current_time = pygame.time.get_ticks()
            if current_time - self.interact_time > self.interact_cooldown:
                self.interacting = True
                self.interact_time = current_time

        # Attack (X or Click) - Remapped from Space
        if keys[pygame.K_x] or pygame.mouse.get_pressed()[0]:
            current_time = pygame.time.get_ticks()
            if current_time - self.attack_time > self.attack_cooldown:
                self.attacking = True
                self.attack_time = current_time
                if self.particle_emitter:
                    base = self.status.replace('_idle', '').replace('_attack', '').replace('_jump', '')
                    if base == 'right':
                        pos = (self.rect.right + 10, self.rect.centery)
                    elif base == 'left':
                        pos = (self.rect.left - 10, self.rect.centery)
                    elif base == 'up':
                        pos = (self.rect.centerx, self.rect.top - 10)
                    else:
                        pos = (self.rect.centerx, self.rect.bottom + 10)
                    self.particle_emitter.emit_sparkle(pos)

        # Dash (C key)
        if keys[pygame.K_c] and not self.dashing:
            current_time = pygame.time.get_ticks()
            if current_time - self.dash_time > 800:  # DASH_COOLDOWN
                self.dashing = True
                self.dash_timer = 8  # DASH_DURATION
                self.dash_time = current_time
                # Dash in facing direction
                base = self.status.replace('_idle', '').replace('_attack', '').replace('_jump', '')
                if base == 'right': self.dash_direction = pygame.math.Vector2(1, 0)
                elif base == 'left': self.dash_direction = pygame.math.Vector2(-1, 0)
                elif base == 'up': self.dash_direction = pygame.math.Vector2(0, -1)
                else: self.dash_direction = pygame.math.Vector2(0, 1)
                # Dash particles
                if self.particle_emitter:
                    for _ in range(6):
                        self.particle_emitter.emit_dust((self.rect.centerx, self.rect.bottom))

        self.sprinting = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        if self.sprinting and self.energy > 0 and self.direction.magnitude() != 0:
            self.speed = PLAYER_SPRINT_SPEED
            self.energy = max(0, self.energy - PLAYER_ENERGY_DRAIN)
        else:
            self.speed = PLAYER_SPEED
            self.sprinting = False

        if not self.sprinting and self.energy < self.max_energy:
            self.energy = min(self.max_energy, self.energy + PLAYER_ENERGY_REGEN)

        # Apply basic gravity every frame
        self._apply_gravity()

    def _apply_gravity(self):
        """Apply gravity to z-axis velocity."""
        from settings import GRAVITY, TERMINAL_VELOCITY
        
        if self.z < 0 or self.z_vel != 0:
            self.z_vel += GRAVITY
            self.z += self.z_vel
            
            if self.z >= 0: # Hit ground
                self.z = 0
                self.z_vel = 0
                # Landing particle
                if self.particle_emitter:
                    self.particle_emitter.emit_dust((self.rect.centerx, self.rect.bottom))

    def get_attack_rect(self):
        """Get the attack hitbox based on facing direction."""
        base = self.status.replace('_idle', '').replace('_attack', '')
        attack_size = 40

        if base == 'right':
            return pygame.Rect(self.rect.right, self.rect.centery - attack_size // 2, attack_size, attack_size)
        elif base == 'left':
            return pygame.Rect(self.rect.left - attack_size, self.rect.centery - attack_size // 2, attack_size, attack_size)
        elif base == 'up':
            return pygame.Rect(self.rect.centerx - attack_size // 2, self.rect.top - attack_size, attack_size, attack_size)
        else:
            return pygame.Rect(self.rect.centerx - attack_size // 2, self.rect.bottom, attack_size, attack_size)

    def take_damage(self, amount):
        """Take damage with invincibility frames."""
        if self.invincible or not self.alive:
            return

        self.health -= amount
        self.invincible = True
        self.invincible_time = pygame.time.get_ticks()

        if self.health <= 0:
            self.health = 0
            self.alive = False

    def gain_xp(self, amount):
        """Gain experience points, level up if enough."""
        self.xp += amount
        if self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.xp_to_next = int(self.xp_to_next * 1.5)
            self.max_health += 10
            self.health = self.max_health
            self.max_energy += 5
            self.energy = self.max_energy
            self.attack_damage += 3
            self.levelup_flash = 40  # Flash for 40 frames
            # Level-up burst particles
            if self.particle_emitter:
                for _ in range(20):
                    self.particle_emitter.emit_sparkle((self.rect.centerx, self.rect.centery))

    def get_status(self):
        """Update animation status (idle vs walking vs attacking)."""
        if self.attacking:
            base = self.status.replace('_idle', '').replace('_attack', '')
            self.status = base + '_attack'
        elif self.direction.x == 0 and self.direction.y == 0:
            if 'idle' not in self.status and 'attack' not in self.status:
                self.status += '_idle'

    def move(self, speed):
        """Move the player and handle collisions."""
        if self.direction.magnitude() != 0:
            self.direction = self.direction.normalize()

        self.hitbox.x += self.direction.x * speed
        self.collision('horizontal')
        self.hitbox.y += self.direction.y * speed
        self.collision('vertical')
        self.rect.center = self.hitbox.center

    def collision(self, direction):
        """Check and resolve collisions with obstacle sprites."""
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.x > 0:
                        self.hitbox.right = sprite.hitbox.left
                    if self.direction.x < 0:
                        self.hitbox.left = sprite.hitbox.right

        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.hitbox.colliderect(self.hitbox):
                    if self.direction.y > 0:
                        self.hitbox.bottom = sprite.hitbox.top
                    if self.direction.y < 0:
                        self.hitbox.top = sprite.hitbox.bottom

    def animate(self):
        """Cycle through animation frames."""
        animation = self.animations.get(self.status, self.animations['down_idle'])

        self.frame_index += self.animation_speed
        if self.frame_index >= len(animation):
            self.frame_index = 0
            self.interacting = False
            if self.attacking:
                self.attacking = False
                base = self.status.replace('_attack', '')
                self.status = base + '_idle' if self.direction.magnitude() == 0 else base

        self.image = animation[int(self.frame_index)]

        if self.invincible:
            self.flash_timer += 1
            if self.flash_timer % 4 < 2:
                self.image = self.image.copy()
                self.image.set_alpha(100)
            else:
                self.image = self.image.copy()
                self.image.set_alpha(255)

    def emit_walk_particles(self):
        """Emit dust particles when walking."""
        if self.particle_emitter and self.direction.magnitude() != 0:
            self.walk_dust_timer += 1
            interval = 8 if self.sprinting else 12
            if self.walk_dust_timer > interval:
                self.walk_dust_timer = 0
                foot_pos = (self.rect.centerx, self.rect.bottom - 6)
                self.particle_emitter.emit_dust(foot_pos)

    def cooldowns(self):
        """Manage interaction and invincibility cooldowns."""
        current_time = pygame.time.get_ticks()
        if current_time - self.interact_time > self.interact_cooldown:
            self.interacting = False

        if self.invincible:
            if current_time - self.invincible_time > self.invincible_duration:
                self.invincible = False
                self.flash_timer = 0

    def update(self):
        self.input()
        self.cooldowns()
        self.get_status()
        self.animate()

        # Dash movement override
        if self.dashing:
            self.dash_timer -= 1
            self.move(18)  # DASH_SPEED
            # Override direction with dash direction
            old_dir = self.direction.copy()
            self.direction = self.dash_direction
            self.move(18)
            self.direction = old_dir
            if self.dash_timer <= 0:
                self.dashing = False
        else:
            self.move(self.speed)

        self.emit_walk_particles()

        # Update combo decay
        if self.combo > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo = 0

        # Level-up flash decay
        if self.levelup_flash > 0:
            self.levelup_flash -= 1
