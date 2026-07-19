"""
trail.py  –  Python/OpenCV port of blade.js

Maintains a short history of timestamped pointer positions and draws a
metallic two-pass gradient blade trail identical to the web version.
"""

import time
import math
import cv2
import numpy as np


class BladeTrail:
    """Keeps up to MAX_POINTS timestamped positions and renders a metallic trail."""

    MAX_POINTS = 14
    MAX_AGE_MS  = 140  # milliseconds — prune older points

    def __init__(self):
        self.points = []  # list of {"x", "y", "t"}

    def update(self, point):
        """Call every frame.

        Parameters
        ----------
        point : tuple (x, y) or None
        """
        now = time.time() * 1000  # ms

        if point is not None:
            self.points.append({"x": point[0], "y": point[1], "t": now})

        # Prune stale points
        self.points = [p for p in self.points if now - p["t"] < self.MAX_AGE_MS]

        if len(self.points) > self.MAX_POINTS:
            self.points = self.points[-self.MAX_POINTS:]

    def draw(self, frame):
        """Render the trail onto frame in-place (two metallic passes)."""
        n = len(self.points)
        if n < 2:
            return

        # Pass 1 – steel-blue shadow outline (wide)
        for i in range(1, n):
            p1 = self.points[i - 1]
            p2 = self.points[i]
            ratio = i / n                        # 0→1 tail→tip

            width = max(1, int(ratio * 11))
            # rgba(110, 140, 180, ratio*0.7)
            alpha_f = ratio * 0.7
            self._draw_line(frame, p1, p2, width, (180, 140, 110), alpha_f)

        # Pass 2 – bright-white core (narrow)
        for i in range(1, n):
            p1 = self.points[i - 1]
            p2 = self.points[i]
            ratio = i / n

            width = max(1, int(ratio * 5))
            # rgba(255, 255, 255, ratio*0.95)
            alpha_f = ratio * 0.95
            self._draw_line(frame, p1, p2, width, (255, 255, 255), alpha_f)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _draw_line(self, frame, p1, p2, width, color_bgr, alpha):
        """Draw a single anti-aliased line segment with alpha blending."""
        x0 = int(p1["x"]); y0 = int(p1["y"])
        x1 = int(p2["x"]); y1 = int(p2["y"])

        if alpha <= 0:
            return

        # Bounding box of the segment (with padding for line width)
        pad = width + 2
        bx0 = max(0, min(x0, x1) - pad)
        by0 = max(0, min(y0, y1) - pad)
        bx1 = min(frame.shape[1], max(x0, x1) + pad)
        by1 = min(frame.shape[0], max(y0, y1) + pad)

        if bx0 >= bx1 or by0 >= by1:
            return

        patch = frame[by0:by1, bx0:bx1].copy()
        cv2.line(
            patch,
            (x0 - bx0, y0 - by0),
            (x1 - bx0, y1 - by0),
            color_bgr,
            width,
            cv2.LINE_AA,
        )
        cv2.addWeighted(patch, alpha, frame[by0:by1, bx0:bx1], 1 - alpha, 0, frame[by0:by1, bx0:bx1])
