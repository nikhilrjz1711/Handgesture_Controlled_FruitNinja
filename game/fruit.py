"""
fruit.py  –  Updated to match the web version:
  • 34 high-res fruit sprites (fruit_01.png … fruit_34.png)
  • Rotation while airborne
  • Sliced-halves animation (two halves fly apart)
  • Per-fruit colour from fruit_colors.json (for juice splash)
"""

import json
import random
import math
import os
import cv2
import numpy as np

from utils.image_loader import load_png_cached, overlay_rotated, rotate_image


# ---------------------------------------------------------------------------
# Load fruit colours from JSON once at module level
# ---------------------------------------------------------------------------
_COLOR_PATH = os.path.join("game_assets", "fruit_colors.json")
try:
    with open(_COLOR_PATH) as _f:
        _color_data = json.load(_f)
except FileNotFoundError:
    _color_data = {}

def _bgr_color(fruit_key):
    """Return (B, G, R) from fruit_colors.json for the given key."""
    c = _color_data.get(fruit_key, {"r": 200, "g": 100, "b": 50})
    return (c.get("b", 50), c.get("g", 100), c.get("r", 200))


# ---------------------------------------------------------------------------
# Preload all 34 fruit sprites (cached via load_png_cached)
# ---------------------------------------------------------------------------
FRUIT_SIZE = 90  # px – matches web version's size:90

FRUIT_KEYS = [f"fruit_{i:02d}" for i in range(1, 35)]
FRUIT_IMAGES = {}

for _key in FRUIT_KEYS:
    _path = os.path.join("game_assets", "fruits", f"{_key}.png")
    try:
        FRUIT_IMAGES[_key] = load_png_cached(_path, size=(FRUIT_SIZE, FRUIT_SIZE))
    except FileNotFoundError:
        pass  # gracefully skip missing sprites

# Fallback to old sprites if none of the new ones load
if not FRUIT_IMAGES:
    for _name, _fname in [("apple", "apple.png"), ("banana", "banana.png"),
                           ("orange", "orange.png"), ("watermelon", "watermelon.png")]:
        _path = os.path.join("game_assets", "fruits", _fname)
        try:
            FRUIT_IMAGES[_name] = load_png_cached(_path, size=(FRUIT_SIZE, FRUIT_SIZE))
        except FileNotFoundError:
            pass


class Fruit:

    def __init__(self, width, height):
        self.size = FRUIT_SIZE

        # Pick a random fruit type
        self.type = random.choice(list(FRUIT_IMAGES.keys()))
        self.image = FRUIT_IMAGES[self.type]
        self.color_bgr = _bgr_color(self.type)

        self.x = float(random.randint(150, width - 150))
        self.y = float(height + 100)

        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-23, -19)       # initial upward velocity
        self.gravity = 0.42                       # matches CONFIG.gravity

        self.rotation = random.uniform(0, 360)   # degrees
        self.rotation_speed = random.uniform(-4, 4)  # degrees/frame

        self.sliced = False
        self.slice_time = 0
        self.slice_angle = random.uniform(0, 360)

        # Each half: local offsets from centre
        self.half1 = {"dx": 0.0, "dy": 0.0, "vx": -3.5, "vy": -4.0, "rot": 0.0, "rot_speed": -3.0}
        self.half2 = {"dx": 0.0, "dy": 0.0, "vx":  3.5, "vy": -5.0, "rot": 0.0, "rot_speed":  3.0}

    # ------------------------------------------------------------------
    def update(self):
        if not self.sliced:
            self.x  += self.vx
            self.y  += self.vy
            self.vy += self.gravity
            self.rotation += self.rotation_speed
        else:
            # Animate sliced halves
            for half in (self.half1, self.half2):
                half["dx"]  += half["vx"]
                half["dy"]  += half["vy"]
                half["vy"]  += self.gravity
                half["rot"] += half["rot_speed"]
            self.slice_time += 1

    # ------------------------------------------------------------------
    def draw(self, frame):
        if not self.sliced:
            self._draw_whole(frame)
        elif self.slice_time < 40:   # show halves for ~40 frames
            self._draw_halves(frame)

    def _draw_whole(self, frame):
        rotated = rotate_image(self.image, self.rotation)
        cx = int(self.x + self.size / 2)
        cy = int(self.y + self.size / 2)
        overlay_rotated(frame, rotated, cx, cy)

    def _draw_halves(self, frame):
        h, w = frame.shape[:2]
        cx_base = int(self.x + self.size / 2)
        cy_base = int(self.y + self.size / 2)

        for half, clip_left in ((self.half1, True), (self.half2, False)):
            rot_total = self.rotation + self.slice_angle + half["rot"]
            cx = cx_base + int(half["dx"])
            cy = cy_base + int(half["dy"])

            # Rotate the base image
            rotated = rotate_image(self.image, rot_total)

            # Clip to left or right half
            half_img = rotated.copy()
            half_h, half_w = half_img.shape[:2]
            if clip_left:
                half_img[:, half_w // 2:] = 0   # zero out right half
            else:
                half_img[:, :half_w // 2] = 0   # zero out left half

            overlay_rotated(frame, half_img, cx, cy)

    # ------------------------------------------------------------------
    def collide(self, finger):
        if finger is None or self.sliced:
            return False

        fx, fy = finger
        cx = self.x + self.size / 2
        cy = self.y + self.size / 2
        dist = math.hypot(fx - cx, fy - cy)

        if dist < 46:
            self.sliced = True
            self.slice_angle = random.uniform(0, 360)
            return True
        return False