"""
effects_py.py  –  Python/NumPy port of the web-version effects.js

Provides:
  JuiceSplash   – burst of coloured particles when a fruit is sliced
  Splatter      – static ink mark that fades out on the background board
  EffectsManager – owns lists of splashes + splatters, drives update/draw
"""

import random
import math
import numpy as np
import cv2


class JuiceSplash:
    """22 coloured particles that fly outward and fade on every fruit slice."""

    def __init__(self, x, y, color):
        """
        Parameters
        ----------
        x, y  : int   screen position of the slice point
        color : tuple (B, G, R) juice colour
        """
        self.x = x
        self.y = y
        self.color = color          # (B, G, R)
        self.particles = []

        for _ in range(22):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(4, 16)
            self.particles.append({
                "x":      float(x),
                "y":      float(y),
                "vx":     math.cos(angle) * speed,
                "vy":     math.sin(angle) * speed - 2.5,
                "radius": random.uniform(1.5, 6.0),
                "alpha":  1.0,
                "gravity": 0.38,
            })

    def update(self):
        for p in self.particles:
            p["x"]  += p["vx"]
            p["y"]  += p["vy"]
            p["vy"] += p["gravity"]
            p["alpha"] -= 0.038
        self.particles = [p for p in self.particles if p["alpha"] > 0]

    def draw(self, frame):
        b, g, r = self.color
        for p in self.particles:
            px = int(p["x"])
            py = int(p["y"])
            radius = max(1, int(p["radius"]))
            alpha = p["alpha"]

            # Clamp so we only draw on-screen
            if px < 0 or py < 0 or px >= frame.shape[1] or py >= frame.shape[0]:
                continue

            # Draw directly onto a temp patch so we can blend
            patch_size = radius * 2 + 4
            x0 = max(0, px - patch_size)
            y0 = max(0, py - patch_size)
            x1 = min(frame.shape[1], px + patch_size)
            y1 = min(frame.shape[0], py + patch_size)
            if x0 >= x1 or y0 >= y1:
                continue

            overlay_patch = frame[y0:y1, x0:x1].copy()
            cv2.circle(
                overlay_patch,
                (px - x0, py - y0),
                radius,
                (b, g, r),
                -1,
                cv2.LINE_AA,
            )
            # Soft glow: second bigger, semi-transparent circle
            cv2.circle(
                overlay_patch,
                (px - x0, py - y0),
                radius + 2,
                (b, g, r),
                -1,
                cv2.LINE_AA,
            )
            cv2.addWeighted(overlay_patch, alpha * 0.7, frame[y0:y1, x0:x1], 1 - alpha * 0.7, 0, frame[y0:y1, x0:x1])

    def alive(self):
        return len(self.particles) > 0


class Splatter:
    """A static ink/juice mark that persists on the board for ~4 s then fades."""

    LIFESPAN = 240  # frames

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.radius = int(random.uniform(8, 30))
        self.alpha = 0.55
        self.life = self.LIFESPAN

    def update(self):
        self.life -= 1
        if self.life < 60:
            self.alpha = (self.life / 60.0) * 0.55

    def draw(self, frame):
        b, g, r = self.color
        x, y = int(self.x), int(self.y)
        radius = self.radius
        a = self.alpha

        # Main blob
        x0 = max(0, x - radius - 6)
        y0 = max(0, y - radius - 6)
        x1 = min(frame.shape[1], x + radius + 6)
        y1 = min(frame.shape[0], y + radius + 6)
        if x0 >= x1 or y0 >= y1:
            return
        patch = frame[y0:y1, x0:x1].copy()
        cv2.circle(patch, (x - x0, y - y0), radius, (b, g, r), -1, cv2.LINE_AA)
        # Minor drops
        for _ in range(3):
            offset = radius * random.uniform(0.8, 1.5)
            angle = random.uniform(0, math.pi * 2)
            dx = int(math.cos(angle) * offset)
            dy = int(math.sin(angle) * offset)
            drop_r = max(1, int(radius * 0.25))
            cv2.circle(patch, (x - x0 + dx, y - y0 + dy), drop_r, (b, g, r), -1, cv2.LINE_AA)
        cv2.addWeighted(patch, a, frame[y0:y1, x0:x1], 1 - a, 0, frame[y0:y1, x0:x1])

    def alive(self):
        return self.life > 0


class EffectsManager:
    """Orchestrates all particle and splatter effects."""

    def __init__(self):
        self.splatters = []   # drawn below fruits (background layer)
        self.splashes  = []   # drawn above fruits (foreground layer)
        self.shake_timer = 0

    def trigger_shake(self):
        """Start a screen-shake counter (drawn via main loop offset)."""
        self.shake_timer = 22

    def trigger_flash(self):
        """Signal a red flash (main loop checks this flag)."""
        self._flash = True

    @property
    def flash_active(self):
        v = getattr(self, "_flash", False)
        self._flash = False
        return v

    def add_splash(self, x, y, color_bgr):
        """Spawn a juice splash and optional splatter mark.

        Parameters
        ----------
        color_bgr : tuple (B, G, R)
        """
        self.splashes.append(JuiceSplash(x, y, color_bgr))
        if random.random() < 0.85:
            self.splatters.append(Splatter(x, y, color_bgr))

    def update(self):
        if self.shake_timer > 0:
            self.shake_timer -= 1

        for s in self.splashes:
            s.update()
        for s in self.splatters:
            s.update()

        self.splashes  = [s for s in self.splashes  if s.alive()]
        self.splatters = [s for s in self.splatters if s.alive()]

    def draw_background(self, frame):
        """Draw ink splatters (below game entities)."""
        for s in self.splatters:
            s.draw(frame)

    def draw_foreground(self, frame):
        """Draw juice particle bursts (above game entities)."""
        for s in self.splashes:
            s.draw(frame)
