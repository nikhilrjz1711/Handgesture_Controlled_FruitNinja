"""
renderer.py  –  All HUD and overlay drawing for the Python desktop version.

Mirrors the visual design of the web version (Fruit Slicer.html):
  • Score badge  (fruit icon + large number + BEST sub-label)
  • Lives HUD    (three X marks, neon-red for lost lives)
  • Multiplier bar (×N label + progress bar strip)
  • FPS badge    (bottom-right styled pill)
  • Floating combo texts (fade-up with gold gradient appearance)
  • Start screen overlay
  • Pause screen overlay
  • Game-over screen overlay
  • Cursor glow (magenta rings matching the web hand cursor)

All drawing is done with OpenCV so there are zero new dependencies.
"""

import math
import cv2
import numpy as np

# ---------------------------------------------------------------------------
# Colour palette (BGR)
# ---------------------------------------------------------------------------
GOLD_LIGHT  = (100, 220, 255)   # #fff6cf   BGR: approx
GOLD_MID    = (50,  226, 255)   # #ffe27a
GOLD_WARM   = (26,  202, 245)   # #ffca3a
GOLD_AMBER  = (10,  152, 245)   # #f5981a
CREAM       = (215, 243, 255)   # #fff3dd
DARK_BG     = (6,   13,  26)    # #1a0d06
GREEN_LIGHT = (90,  255, 166)   # #a6ff7a
GREEN_MID   = (47,  194, 78)    # #4ec22f
NEON_RED    = (34,  34,  255)   # #ff2222
WHITE       = (255, 255, 255)
BLACK       = (0,   0,   0)
AMBER       = (0,   150, 255)   # fallback

# ---------------------------------------------------------------------------
# Font aliases
# ---------------------------------------------------------------------------
FONT_BOLD   = cv2.FONT_HERSHEY_DUPLEX
FONT_PLAIN  = cv2.FONT_HERSHEY_SIMPLEX


def _alpha_rect(frame, x0, y0, x1, y1, color_bgr, alpha, radius=0):
    """Draw a semi-transparent filled rectangle (or rounded rect) on frame."""
    patch = frame[y0:y1, x0:x1].copy()
    if radius > 0:
        overlay = patch.copy()
        cv2.rectangle(overlay, (0, 0), (x1 - x0, y1 - y0), color_bgr, -1)
        # Simple corner masking via ellipses
        for cx, cy in [(radius, radius), (x1-x0-radius, radius),
                       (radius, y1-y0-radius), (x1-x0-radius, y1-y0-radius)]:
            cv2.ellipse(overlay, (cx, cy), (radius, radius), 0, 0, 360, color_bgr, -1)
    else:
        overlay = np.full_like(patch, color_bgr)
    cv2.addWeighted(overlay, alpha, patch, 1 - alpha, 0, patch)
    frame[y0:y1, x0:x1] = patch


def _outline_text(frame, text, x, y, font, scale, fg, outline, thickness, outline_thickness):
    """Draw text with a dark outline (stroke) beneath the foreground colour."""
    cv2.putText(frame, text, (x, y), font, scale, outline, outline_thickness, cv2.LINE_AA)
    cv2.putText(frame, text, (x, y), font, scale, fg, thickness, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Score badge (top-left)
# ---------------------------------------------------------------------------
def draw_score_hud(frame, score, best, fruit_icon=None):
    """
    Draws a score badge at the top-left:
      [fruit icon]  <score>
                    BEST: <best>

    Parameters
    ----------
    fruit_icon : numpy array (BGRA) or None  – small icon to show beside score
    """
    h, w = frame.shape[:2]
    margin = max(14, int(h * 0.025))
    icon_size = max(35, int(h * 0.06))

    x = margin
    y = margin

    # Draw fruit icon
    if fruit_icon is not None:
        icon = cv2.resize(fruit_icon, (icon_size, icon_size))
        ix0 = x
        iy0 = y
        ix1 = ix0 + icon_size
        iy1 = iy0 + icon_size
        if ix1 <= w and iy1 <= h:
            if icon.shape[2] == 4:
                alpha = icon[:, :, 3:4] / 255.0
                frame[iy0:iy1, ix0:ix1] = (
                    alpha * icon[:, :, :3] + (1 - alpha) * frame[iy0:iy1, ix0:ix1]
                ).astype(np.uint8)
            else:
                frame[iy0:iy1, ix0:ix1] = icon[:, :, :3]

    # Score number
    score_str = str(score)
    font_scale = max(0.8, h / 720 * 1.4)
    thickness = max(2, int(font_scale * 2))
    tx = x + icon_size + 8
    ty = y + int(icon_size * 0.8)

    # Dark outline
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        cv2.putText(frame, score_str, (tx + dx, ty + dy), FONT_BOLD,
                    font_scale, (4, 29, 58), thickness + 1, cv2.LINE_AA)
    # Gold fill
    cv2.putText(frame, score_str, (tx, ty), FONT_BOLD,
                font_scale, (43, 205, 255), thickness, cv2.LINE_AA)  # #ffcd2b

    # BEST sub-label
    best_str = f"BEST: {best}"
    best_scale = max(0.4, h / 720 * 0.55)
    bx = tx
    by = ty + int(icon_size * 0.3)
    cv2.putText(frame, best_str, (bx, by), FONT_PLAIN,
                best_scale, (140, 180, 209), max(1, thickness - 1), cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Lives HUD (top-right X marks)
# ---------------------------------------------------------------------------
def draw_lives_hud(frame, lives, max_lives=3):
    """
    Draws X marks in the top-right corner.
    Active lives = dark charcoal X; lost lives = bright neon-red X.
    """
    h, w = frame.shape[:2]
    margin = max(14, int(h * 0.025))
    font_scale = max(0.9, h / 720 * 1.3)
    thickness = max(2, int(font_scale * 2))

    # Measure single X width
    (tw, th), _ = cv2.getTextSize("X", FONT_BOLD, font_scale, thickness)
    gap = max(8, int(h * 0.02))

    total_w = max_lives * tw + (max_lives - 1) * gap
    x_start = w - margin - total_w
    y = margin + th

    for i in range(max_lives):
        cx = x_start + i * (tw + gap)
        is_lost = i >= lives
        if is_lost:
            # Neon-red X
            for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
                cv2.putText(frame, "X", (cx + dx, y + dy), FONT_BOLD,
                            font_scale, BLACK, thickness + 2, cv2.LINE_AA)
            cv2.putText(frame, "X", (cx, y), FONT_BOLD,
                        font_scale, NEON_RED, thickness, cv2.LINE_AA)
        else:
            # Dark charcoal X (slot)
            cv2.putText(frame, "X", (cx, y), FONT_BOLD,
                        font_scale, (44, 33, 27), thickness, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Multiplier HUD (top-right, below lives)
# ---------------------------------------------------------------------------
def draw_multiplier_hud(frame, multiplier, progress):
    """
    Draws a small multiplier widget:
      SCORE MULTIPLIER   ×N
      [====            ]
    """
    h, w = frame.shape[:2]
    margin = max(14, int(h * 0.025))

    bar_w = max(150, int(w * 0.18))
    bar_h = max(10, int(h * 0.016))

    # Position: upper-right, below lives X's
    x = w - margin - bar_w
    y_top = max(80, int(h * 0.14))

    # Background pill
    _alpha_rect(frame,
                x - 8, y_top - 4,
                x + bar_w + 8, y_top + bar_h + 32,
                (12, 20, 28), 0.72, radius=6)

    # Label row
    lbl_scale = max(0.35, h / 720 * 0.5)
    cv2.putText(frame, "SCORE MULTIPLIER", (x, y_top + 14),
                FONT_PLAIN, lbl_scale, (171, 201, 217), 1, cv2.LINE_AA)
    mult_str = f"x{multiplier}"
    cv2.putText(frame, mult_str, (x + bar_w - 28, y_top + 14),
                FONT_PLAIN, lbl_scale * 1.2, (106, 255, 139), 1, cv2.LINE_AA)

    # Bar track
    bx0 = x; bx1 = x + bar_w
    by0 = y_top + 20; by1 = by0 + bar_h
    cv2.rectangle(frame, (bx0, by0), (bx1, by1), (20, 20, 20), -1, cv2.LINE_AA)

    # Bar fill
    fill_w = int(bar_w * min(progress, 100) / 100)
    if fill_w > 0:
        cv2.rectangle(frame, (bx0, by0), (bx0 + fill_w, by1),
                      (90, 220, 61), -1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# FPS badge (bottom-right)
# ---------------------------------------------------------------------------
def draw_fps_badge(frame, fps):
    """Styled semi-transparent FPS readout bottom-right."""
    h, w = frame.shape[:2]
    margin = max(12, int(h * 0.022))

    fps_str = str(fps)
    lbl_scale = max(0.3, h / 720 * 0.42)
    num_scale = max(0.5, h / 720 * 0.75)

    (lw, lh), _ = cv2.getTextSize("FPS", FONT_PLAIN, lbl_scale, 1)
    (nw, nh), _ = cv2.getTextSize(fps_str, FONT_BOLD, num_scale, 2)

    pad_x = 10; pad_y = 8
    box_w = max(lw, nw) + pad_x * 2
    box_h = lh + nh + pad_y * 3

    bx0 = w - margin - box_w
    by0 = h - margin - box_h
    bx1 = w - margin
    by1 = h - margin

    _alpha_rect(frame, bx0, by0, bx1, by1, (3, 6, 10), 0.55, radius=6)
    cv2.rectangle(frame, (bx0, by0), (bx1, by1), (255, 255, 255, 26), 1, cv2.LINE_AA)

    # Label
    cv2.putText(frame, "FPS",
                (bx0 + pad_x, by0 + pad_y + lh),
                FONT_PLAIN, lbl_scale, (168, 160, 154), 1, cv2.LINE_AA)
    # Number
    cv2.putText(frame, fps_str,
                (bx0 + pad_x, by0 + pad_y + lh + pad_y + nh),
                FONT_BOLD, num_scale, WHITE, 2, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Cursor glow (magenta rings)
# ---------------------------------------------------------------------------
def draw_cursor(frame, finger):
    """Draw the magenta glow cursor at the fingertip position."""
    if finger is None:
        return
    x, y = int(finger[0]), int(finger[1])
    h, w = frame.shape[:2]
    if x < 0 or y < 0 or x >= w or y >= h:
        return

    # Outer glow ring (semi-transparent)
    pad = 22
    x0 = max(0, x - pad); y0 = max(0, y - pad)
    x1 = min(w, x + pad); y1 = min(h, y + pad)
    if x0 < x1 and y0 < y1:
        patch = frame[y0:y1, x0:x1].copy()
        cv2.circle(patch, (x - x0, y - y0), 18, (255, 0, 255), 2, cv2.LINE_AA)
        cv2.circle(patch, (x - x0, y - y0), 10, (255, 0, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(patch, 0.6, frame[y0:y1, x0:x1], 0.4, 0, frame[y0:y1, x0:x1])
    # White centre dot
    cv2.circle(frame, (x, y), 4, WHITE, -1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Floating combo text
# ---------------------------------------------------------------------------
def draw_floating_texts(frame, texts):
    """
    Render floating combo text items.

    Each item in texts: { x, y, text1, text2, life (0→1), vy, scale }
    """
    for ft in texts:
        x = int(ft["x"])
        y = int(ft["y"])
        alpha = max(0.0, min(1.0, ft["life"]))
        scale = ft.get("scale", 1.0)

        if alpha <= 0:
            continue

        # Bounding patch
        pad = 120
        x0 = max(0, x - pad); y0 = max(0, y - pad)
        x1 = min(frame.shape[1], x + pad); y1 = min(frame.shape[0], y + pad)
        if x0 >= x1 or y0 >= y1:
            continue

        patch = frame[y0:y1, x0:x1].copy()
        lx = x - x0; ly = y - y0

        font_scale1 = max(0.4, scale * 0.65)
        font_scale2 = max(0.5, scale * 1.0)

        # Combo label (e.g. "3 FRUIT COMBO")
        t1 = ft.get("text1", "")
        (tw1, _), _ = cv2.getTextSize(t1, FONT_BOLD, font_scale1, 2)
        tx1 = lx - tw1 // 2
        _outline_text(patch, t1, tx1, ly - 10,
                      FONT_BOLD, font_scale1,
                      (43, 205, 255), (4, 35, 70), 2, 4)

        # Bonus score (e.g. "+5")
        t2 = ft.get("text2", "")
        (tw2, _), _ = cv2.getTextSize(t2, FONT_BOLD, font_scale2, 3)
        tx2 = lx - tw2 // 2
        _outline_text(patch, t2, tx2, ly + 30,
                      FONT_BOLD, font_scale2,
                      (200, 230, 255), (4, 35, 70), 3, 6)

        cv2.addWeighted(patch, alpha, frame[y0:y1, x0:x1], 1 - alpha, 0,
                        frame[y0:y1, x0:x1])


# ---------------------------------------------------------------------------
# Start screen overlay
# ---------------------------------------------------------------------------
def draw_start_screen(frame, best):
    """Full-screen start card overlaid on frame."""
    h, w = frame.shape[:2]

    # Dark radial backdrop
    _alpha_rect(frame, 0, 0, w, h, (3, 6, 26), 0.55)

    # Card
    card_w = min(int(w * 0.55), 460)
    card_h = min(int(h * 0.65), 380)
    cx = (w - card_w) // 2
    cy = (h - card_h) // 2

    _alpha_rect(frame, cx, cy, cx + card_w, cy + card_h, (19, 36, 58), 0.88, radius=14)
    cv2.rectangle(frame, (cx, cy), (cx + card_w, cy + card_h), (150, 214, 255), 2, cv2.LINE_AA)

    # Title "FRUIT SLICER"
    title_scale = max(1.0, h / 720 * 1.8)
    t1 = "FRUIT"
    t2 = "SLICER"
    for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
        cv2.putText(frame, t1, (cx + card_w // 2 - 80 + dx, cy + 80 + dy),
                    FONT_BOLD, title_scale, (4, 35, 70), 5, cv2.LINE_AA)
        cv2.putText(frame, t2, (cx + card_w // 2 - 100 + dx, cy + 80 + int(title_scale * 40) + dy),
                    FONT_BOLD, title_scale, (4, 35, 70), 5, cv2.LINE_AA)
    cv2.putText(frame, t1, (cx + card_w // 2 - 80, cy + 80),
                FONT_BOLD, title_scale, (43, 205, 255), 4, cv2.LINE_AA)
    cv2.putText(frame, t2, (cx + card_w // 2 - 100, cy + 80 + int(title_scale * 40)),
                FONT_BOLD, title_scale, (43, 205, 255), 4, cv2.LINE_AA)

    # Subtitle
    sub_scale = max(0.4, h / 720 * 0.55)
    lines = [
        "Move your INDEX FINGER to slice fruits.",
        "Dodge the bombs!  Miss 3 fruits and it's over.",
    ]
    for i, line in enumerate(lines):
        (tw, _), _ = cv2.getTextSize(line, FONT_PLAIN, sub_scale, 1)
        tx = cx + (card_w - tw) // 2
        cv2.putText(frame, line, (tx, cy + 185 + i * 26),
                    FONT_PLAIN, sub_scale, CREAM, 1, cv2.LINE_AA)

    # Play button
    btn_scale = max(0.6, h / 720 * 0.8)
    btn_label = "[ SPACE / ENTER to PLAY ]"
    (bw, bh), _ = cv2.getTextSize(btn_label, FONT_BOLD, btn_scale, 2)
    bx = cx + (card_w - bw) // 2
    by_top = cy + 240
    _alpha_rect(frame, bx - 12, by_top - bh - 6, bx + bw + 12, by_top + 10,
                (22, 158, 47), 0.88, radius=8)
    cv2.rectangle(frame, (bx - 12, by_top - bh - 6), (bx + bw + 12, by_top + 10),
                  (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, btn_label, (bx, by_top), FONT_BOLD, btn_scale, WHITE, 2, cv2.LINE_AA)

    # Best score
    if best > 0:
        best_scale = max(0.38, h / 720 * 0.5)
        best_str = f"BEST: {best}"
        (bsw, _), _ = cv2.getTextSize(best_str, FONT_PLAIN, best_scale, 1)
        bsx = cx + (card_w - bsw) // 2
        cv2.putText(frame, best_str, (bsx, cy + card_h - 18),
                    FONT_PLAIN, best_scale, (154, 205, 211), 1, cv2.LINE_AA)

    # Hint
    hint = "P = Pause   Q = Quit"
    hint_scale = max(0.32, h / 720 * 0.42)
    (hw, _), _ = cv2.getTextSize(hint, FONT_PLAIN, hint_scale, 1)
    cv2.putText(frame, hint, (cx + (card_w - hw) // 2, cy + card_h - 2),
                FONT_PLAIN, hint_scale, (140, 180, 200), 1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Pause screen overlay
# ---------------------------------------------------------------------------
def draw_pause_screen(frame):
    """Semi-transparent pause overlay card."""
    h, w = frame.shape[:2]
    _alpha_rect(frame, 0, 0, w, h, (3, 6, 26), 0.5)

    card_w = min(int(w * 0.42), 340)
    card_h = min(int(h * 0.38), 200)
    cx = (w - card_w) // 2
    cy = (h - card_h) // 2

    _alpha_rect(frame, cx, cy, cx + card_w, cy + card_h, (19, 36, 58), 0.92, radius=14)
    cv2.rectangle(frame, (cx, cy), (cx + card_w, cy + card_h), (150, 214, 255), 2, cv2.LINE_AA)

    title_scale = max(0.9, h / 720 * 1.4)
    title = "PAUSED"
    (tw, th), _ = cv2.getTextSize(title, FONT_BOLD, title_scale, 3)
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        cv2.putText(frame, title, (cx + (card_w - tw) // 2 + dx, cy + 70 + dy),
                    FONT_BOLD, title_scale, (4, 35, 70), 5, cv2.LINE_AA)
    cv2.putText(frame, title, (cx + (card_w - tw) // 2, cy + 70),
                FONT_BOLD, title_scale, (43, 205, 255), 3, cv2.LINE_AA)

    resume_scale = max(0.45, h / 720 * 0.6)
    resume = "[ P / ESC to RESUME ]"
    (rw, _), _ = cv2.getTextSize(resume, FONT_BOLD, resume_scale, 2)
    _alpha_rect(frame,
                cx + (card_w - rw) // 2 - 10, cy + 110 - 20,
                cx + (card_w - rw) // 2 + rw + 10, cy + 110 + 14,
                (22, 158, 47), 0.88, radius=6)
    cv2.putText(frame, resume, (cx + (card_w - rw) // 2, cy + 110),
                FONT_BOLD, resume_scale, WHITE, 2, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Game over screen overlay
# ---------------------------------------------------------------------------
def draw_game_over_screen(frame, score, best):
    """Full-screen game-over card."""
    h, w = frame.shape[:2]
    _alpha_rect(frame, 0, 0, w, h, (0, 0, 0), 0.65)

    card_w = min(int(w * 0.55), 460)
    card_h = min(int(h * 0.6), 340)
    cx = (w - card_w) // 2
    cy = (h - card_h) // 2

    _alpha_rect(frame, cx, cy, cx + card_w, cy + card_h, (19, 36, 58), 0.92, radius=14)
    cv2.rectangle(frame, (cx, cy), (cx + card_w, cy + card_h), (150, 214, 255), 2, cv2.LINE_AA)

    # "GAME OVER" title
    title_scale = max(1.0, h / 720 * 1.6)
    title = "GAME OVER"
    (tw, th), _ = cv2.getTextSize(title, FONT_BOLD, title_scale, 4)
    for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
        cv2.putText(frame, title,
                    (cx + (card_w - tw) // 2 + dx, cy + 80 + dy),
                    FONT_BOLD, title_scale, (4, 35, 70), 6, cv2.LINE_AA)
    cv2.putText(frame, title, (cx + (card_w - tw) // 2, cy + 80),
                FONT_BOLD, title_scale, NEON_RED, 4, cv2.LINE_AA)

    # "Score" label
    lbl_scale = max(0.4, h / 720 * 0.55)
    lbl = "Score"
    (lw, _), _ = cv2.getTextSize(lbl, FONT_PLAIN, lbl_scale, 1)
    cv2.putText(frame, lbl, (cx + (card_w - lw) // 2, cy + 120),
                FONT_PLAIN, lbl_scale, CREAM, 1, cv2.LINE_AA)

    # Score number (big gold)
    score_scale = max(1.0, h / 720 * 2.0)
    score_str = str(score)
    (sw, _), _ = cv2.getTextSize(score_str, FONT_BOLD, score_scale, 4)
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        cv2.putText(frame, score_str, (cx + (card_w - sw) // 2 + dx, cy + 185 + dy),
                    FONT_BOLD, score_scale, (4, 35, 70), 6, cv2.LINE_AA)
    cv2.putText(frame, score_str, (cx + (card_w - sw) // 2, cy + 185),
                FONT_BOLD, score_scale, (43, 205, 255), 4, cv2.LINE_AA)

    # Best score line
    is_new_best = score >= best and score > 0
    if is_new_best:
        best_label = f"NEW BEST!  {best}"
        best_colour = (90, 255, 166)
    else:
        best_label = f"Best  {best}"
        best_colour = (154, 189, 211)
    best_scale = max(0.38, h / 720 * 0.5)
    (bw, _), _ = cv2.getTextSize(best_label, FONT_PLAIN, best_scale, 1)
    cv2.putText(frame, best_label, (cx + (card_w - bw) // 2, cy + 225),
                FONT_PLAIN, best_scale, best_colour, 1, cv2.LINE_AA)

    # Restart hint
    r_scale = max(0.45, h / 720 * 0.6)
    r_label = "[ R to PLAY AGAIN ]"
    (rw, _), _ = cv2.getTextSize(r_label, FONT_BOLD, r_scale, 2)
    _alpha_rect(frame,
                cx + (card_w - rw) // 2 - 10, cy + 255 - 22,
                cx + (card_w - rw) // 2 + rw + 10, cy + 255 + 14,
                (22, 158, 47), 0.88, radius=6)
    cv2.putText(frame, r_label, (cx + (card_w - rw) // 2, cy + 255),
                FONT_BOLD, r_scale, WHITE, 2, cv2.LINE_AA)

    quit_scale = max(0.32, h / 720 * 0.42)
    quit_label = "Q = Quit"
    (qw, _), _ = cv2.getTextSize(quit_label, FONT_PLAIN, quit_scale, 1)
    cv2.putText(frame, quit_label, (cx + (card_w - qw) // 2, cy + card_h - 10),
                FONT_PLAIN, quit_scale, (140, 180, 200), 1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Red flash effect (bomb hit)
# ---------------------------------------------------------------------------
def draw_flash(frame, intensity=0.65):
    """Overlay a red flash on the frame (intensity 0→1)."""
    _alpha_rect(frame, 0, 0, frame.shape[1], frame.shape[0], (40, 70, 255), intensity)
