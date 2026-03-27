"""
==========================================================
  BARDORA - Particle System
==========================================================
"""

import pygame
import random
import math


class Particle:
    """A single particle with position, velocity, lifetime."""

    def __init__(self, pos, color, velocity, lifetime, size):
        self.x, self.y = pos
        self.vx, self.vy = velocity
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.size = size
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface, offset):
        if not self.alive:
            return
        
        # Optimization: Don't create new Surface every frame.
        # If we need alpha fading, we can check if it's high enough to just draw solid
        # or accept that small particles don't need perfect alpha blending if they are tiny dust.
        # However, for leaves and sparkles, alpha is nice.
        # FASTEST: direct shape drawing.
        # COMPROMISE: Use a special surface only if alpha < 255.
        
        ratio = self.lifetime / self.max_lifetime
        current_size = max(1, int(self.size * ratio))
        
        sx = int(self.x - offset[0])
        sy = int(self.y - offset[1])
        
        # Draw directly to screen (much faster, lose alpha fade on individual particles)
        # But wait, we can pass (r,g,b,a) to draw circle? NO, Pygame draw.circle ignores alpha on color unless drawing to surface with per-pixel alpha.
        # The main screen DOES NOT usually have per-pixel alpha enabled for performance.
        # So we have to Blit a surface if we really need alpha.
        # BUT: For thousands of particles, this kills FPS.
        # SOLUTION: For small "dust", just draw solid colors that get smaller? 
        # OR: Pre-allocate a "particle scratchpad" surface.
        
        # Let's try direct drawing with size reduction as "fade".
        
        if len(self.color) == 4:
            color = self.color[:3]
        else:
            color = self.color
            
        pygame.draw.circle(surface, color, (sx, sy), current_size)


class ParticleEmitter:
    """Manages a collection of particles for effects like footsteps, dust, glow."""

    def __init__(self):
        self.particles = []
        # We could add a shared surface here if we really wanted alpha, 
        # but simplicity is speed.

    def emit_dust(self, pos):
        """Emit small dust particles (player walking)."""
        # Reduce count for performance
        if len(self.particles) > 100: return 
        
        for _ in range(2):
            color = random.choice([(180, 160, 130), (160, 140, 110), (200, 180, 150)])
            velocity = (random.uniform(-15, 15), random.uniform(-20, -5))
            lifetime = random.uniform(0.3, 0.5)
            size = random.randint(2, 3)
            self.particles.append(Particle(pos, color, velocity, lifetime, size))

    def emit_sparkle(self, pos):
        """Emit sparkle particles (item pick up, magic)."""
        for _ in range(5):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(30, 80)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            color = random.choice([(255, 255, 100), (255, 220, 50), (255, 200, 80)])
            lifetime = random.uniform(0.4, 0.9)
            size = random.randint(2, 4)
            self.particles.append(Particle(pos, color, velocity, lifetime, size))

    def emit_leaves(self, pos):
        """Emit green leaf particles (tree interaction)."""
        if len(self.particles) > 150: return
        
        for _ in range(3):
            velocity = (random.uniform(-30, 30), random.uniform(-50, -20))
            color = random.choice([(40, 140, 50), (60, 160, 70), (30, 120, 40)])
            lifetime = random.uniform(0.5, 1.0)
            size = random.randint(3, 5)
            self.particles.append(Particle(pos, color, velocity, lifetime, size))

    def update(self, dt):
        # Update existing
        for p in self.particles:
            p.update(dt)
        # Filter dead
        self.particles = [p for p in self.particles if p.alive]
        # Hard cap
        if len(self.particles) > 500:
            self.particles = self.particles[-500:]

    def draw(self, surface, offset):
        for p in self.particles:
            p.draw(surface, offset)
