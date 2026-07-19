"""
bomb.py  –  Updated to match web version:
  • Rotation while airborne
  • Animated glowing spark at the fuse tip
"""

import random
import math
import os
import cv2
import numpy as np

from utils.image_loader import load_png_cached, overlay_rotated, rotate_image


BOMB_SIZE = 85  # matches web Bomb.size

_BOMB_PATH = os.path.join("game_assets", "bomb", "bomb.png")
_bomb_base = load_png_cached(_BOMB_PATH, size=(BOMB_SIZE, BOMB_SIZE))


class Bomb:

    def __init__(self, width, height):
        self.image = _bomb_base
        self.size  = BOMB_SIZE

        self.x = float(random.randint(150, width - 150))
        self.y = float(height + 100)

        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-22, -18)
        self.gravity = 0.42

        self.rotation = 0.0
        self.rotation_speed = (1 if random.random() > 0.5 else -1) * random.uniform(1.5, 3.0)
        self.spark_time = 0

        self.hit = False

    # ------------------------------------------------------------------
    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += self.gravity
        self.rotation    += self.rotation_speed
        self.spark_time  += 1

    # ------------------------------------------------------------------
    def draw(self, frame):
        # Rotate bomb image
        rotated = rotate_image(self.image, self.rotation)
        cx = int(self.x + self.size / 2)
        cy = int(self.y + self.size / 2)
        overlay_rotated(frame, rotated, cx, cy)

        if not self.hit:
            self._draw_spark(frame, cx, cy)

    def _draw_spark(self, frame, bomb_cx, bomb_cy):
        """Draw an animated glowing spark at the bomb fuse tip."""
        fuse_dist  = 26
        fuse_angle = math.radians(self.rotation) - math.pi / 3
        fx = int(bomb_cx + math.cos(fuse_angle) * fuse_dist)
        fy = int(bomb_cy + math.sin(fuse_angle) * fuse_dist)

        pulse = math.sin(self.spark_time * 0.7)
        outer_r = max(1, int(6 + pulse * 2))
        inner_r = 3

        h, w = frame.shape[:2]
        if 0 <= fx < w and 0 <= fy < h:
            pad = outer_r + 6
            x0 = max(0, fx - pad); y0 = max(0, fy - pad)
            x1 = min(w, fx + pad); y1 = min(h, fy + pad)
            if x0 < x1 and y0 < y1:
                patch = frame[y0:y1, x0:x1].copy()
                lx = fx - x0; ly = fy - y0
                # Orange outer glow
                cv2.circle(patch, (lx, ly), outer_r, (0, 163, 255), -1, cv2.LINE_AA)
                # White inner core
                cv2.circle(patch, (lx, ly), inner_r, (255, 255, 255), -1, cv2.LINE_AA)
                # Blend with glow
                cv2.addWeighted(patch, 0.85, frame[y0:y1, x0:x1], 0.15, 0, frame[y0:y1, x0:x1])
                # Extra glow halo
                glow = frame[y0:y1, x0:x1].copy()
                cv2.circle(glow, (lx, ly), outer_r + 4, (0, 85, 255), -1, cv2.LINE_AA)
                cv2.addWeighted(glow, 0.3, frame[y0:y1, x0:x1], 0.7, 0, frame[y0:y1, x0:x1])

    # ------------------------------------------------------------------
    def collide(self, finger):
        if finger is None or self.hit:
            return False

        fx, fy = finger
        cx = self.x + self.size / 2
        cy = self.y + self.size / 2
        dist = math.hypot(fx - cx, fy - cy)

        if dist < 40:
            self.hit = True
            return True
        return False