"""
main.py  –  Python desktop Fruit Slicer, fully upgraded to match the web version.

Game states
-----------
  START   – title card shown; SPACE / ENTER to begin
  PLAYING – active gameplay
  PAUSED  – press P or ESC to toggle
  OVER    – game-over card; R to restart, Q to quit

Draw pipeline (per-frame, matches web version layer order)
-----------
  1. Background image
  2. Background splatters  (effects layer)
  3. Fruits & Bombs
  4. Juice splash particles (effects layer)
  5. Blade trail
  6. Floating combo texts
  7. Cursor glow
  8. HUD (score, lives, FPS, multiplier)
  9. Overlay (start / pause / game-over)
 10. Toast notifications
 11. Screen-shake offset (applied to display window)
"""

import cv2
import math
import random
import time

from gestures.detector import HandDetector
from utils.fps import FPS
from utils.image_loader import load_png_cached

from game.sound import SoundManager
from game.game_engine import GameEngine
from game.score import ScoreBoard

from game.effects_py import EffectsManager
from game.trail import BladeTrail
from game import renderer


# ---------------------------------------------------------------------------
# Toast notification system
# ---------------------------------------------------------------------------
class Toast:
    DURATION = 2.5   # seconds

    def __init__(self):
        self._message = ""
        self._expire  = 0.0

    def show(self, message):
        self._message = message
        self._expire  = time.time() + self.DURATION

    def draw(self, frame):
        if not self._message or time.time() > self._expire:
            return
        h, w = frame.shape[:2]
        alpha = min(1.0, (self._expire - time.time()) / 0.3)   # fade out last 0.3 s

        scale = max(0.4, h / 720 * 0.55)
        (tw, th), _ = cv2.getTextSize(self._message, renderer.FONT_PLAIN, scale, 1)

        pad_x, pad_y = 16, 8
        box_w = tw + pad_x * 2
        box_h = th + pad_y * 2

        bx0 = (w - box_w) // 2
        by0 = h - int(h * 0.18) - box_h
        bx1 = bx0 + box_w
        by1 = by0 + box_h

        renderer._alpha_rect(frame, bx0, by0, bx1, by1, (6, 12, 20), 0.88 * alpha, radius=6)
        cv2.rectangle(frame, (bx0, by0), (bx1, by1),
                      tuple(int(c * alpha) for c in (160, 220, 244)), 1, cv2.LINE_AA)
        text_color = tuple(int(c * alpha) for c in renderer.CREAM)
        cv2.putText(frame, self._message,
                    (bx0 + pad_x, by1 - pad_y),
                    renderer.FONT_PLAIN, scale, text_color, 1, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Flash effect timer
# ---------------------------------------------------------------------------
class FlashEffect:
    def __init__(self):
        self._active = False
        self._start  = 0.0
        self.DURATION = 0.45   # seconds, same as web

    def trigger(self):
        self._active = True
        self._start  = time.time()

    def draw(self, frame):
        if not self._active:
            return
        elapsed = time.time() - self._start
        if elapsed >= self.DURATION:
            self._active = False
            return
        # intensity ramps from 0.85 → 0
        intensity = 0.85 * (1 - elapsed / self.DURATION)
        renderer.draw_flash(frame, intensity)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():

    WIDTH  = 1280
    HEIGHT = 720

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    cv2.namedWindow("Fruit Slicer", cv2.WINDOW_NORMAL)

    # Load background
    background = cv2.imread("game_assets/background/background_plain.png")
    if background is None:
        raise FileNotFoundError("Background image not found! "
                                "Check game_assets/background/background_plain.png")
    background = cv2.resize(background, (WIDTH, HEIGHT))

    # Load score-icon (fruit_04.png, same as web HUD)
    try:
        score_icon = load_png_cached("game_assets/fruits/fruit_04.png", size=(55, 55))
    except FileNotFoundError:
        score_icon = None

    # Systems
    detector  = HandDetector()
    fps_counter = FPS()
    toast       = Toast()
    flash_fx    = FlashEffect()

    sound = SoundManager()

    # Game objects (created fresh on each (re)start)
    def make_fresh():
        return GameEngine(WIDTH, HEIGHT), ScoreBoard(), EffectsManager(), BladeTrail()

    game, scoreboard, effects, blade = make_fresh()

    # Game state
    state    = "START"   # START | PLAYING | PAUSED | OVER
    shake_timer = 0
    finger = None
    fps = 60

    sound.play_music()

    while True:

        success, frame = cap.read()
        if not success:
            break
        frame = cv2.flip(frame, 1)

        # --- Hand tracking (always running so HUD is responsive) ---
        frame = detector.findHands(frame)
        lmList = detector.findPosition(frame)

        finger = None
        if lmList:
            finger = (lmList[8][1], lmList[8][2])

        # ----------------------------------------------------------------
        # State: START
        # ----------------------------------------------------------------
        if state == "START":
            game_frame = background.copy()
            renderer.draw_start_screen(game_frame, scoreboard.best)
            toast.draw(game_frame)
            if finger:
                renderer.draw_cursor(game_frame, finger)

            cv2.imshow("Fruit Slicer", game_frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord(" "), 13):   # SPACE or ENTER
                state = "PLAYING"
            elif key == ord("q"):
                break

            continue

        # ----------------------------------------------------------------
        # State: PAUSED
        # ----------------------------------------------------------------
        if state == "PAUSED":
            game_frame = background.copy()
            effects.draw_background(game_frame)
            game.draw(game_frame)
            effects.draw_foreground(game_frame)
            renderer.draw_score_hud(game_frame, scoreboard.score, scoreboard.best, score_icon)
            renderer.draw_lives_hud(game_frame, scoreboard.lives)
            renderer.draw_multiplier_hud(game_frame, scoreboard.multiplier, scoreboard.multiplier_progress)
            renderer.draw_fps_badge(game_frame, fps)
            renderer.draw_pause_screen(game_frame)

            cv2.imshow("Fruit Slicer", game_frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("p"), 27):   # P or ESC
                state = "PLAYING"
            elif key == ord("q"):
                break

            continue

        # ----------------------------------------------------------------
        # State: OVER
        # ----------------------------------------------------------------
        if state == "OVER":
            game_frame = background.copy()
            effects.draw_background(game_frame)
            game.draw(game_frame)
            effects.draw_foreground(game_frame)
            renderer.draw_game_over_screen(game_frame, scoreboard.score, scoreboard.best)
            toast.draw(game_frame)

            cv2.imshow("Fruit Slicer", game_frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("r"):
                game, scoreboard, effects, blade = make_fresh()
                state = "PLAYING"
                sound.play_music()
            elif key == ord("q"):
                break

            continue

        # ----------------------------------------------------------------
        # State: PLAYING
        # ----------------------------------------------------------------

        # Blade trail update (only while playing)
        blade.update(finger)

        # Game logic
        game.spawn_objects()
        game.update()

        # Collision detection with effects
        game.check_collisions(finger, scoreboard, sound, effects)
        effects.update()

        # Flash effect from bomb hit
        if effects.flash_active:
            flash_fx.trigger()

        # Screen-shake integration
        if effects.shake_timer > 0:
            shake_timer = effects.shake_timer
        if shake_timer > 0:
            shake_timer -= 1

        # Toasts from engine
        for msg in game.pop_toasts():
            toast.show(msg)

        if scoreboard.is_new_best and scoreboard.game_over():
            toast.show("NEW HIGH SCORE!")
        if scoreboard.game_over():
            state = "OVER"

        # ---- DRAW PIPELINE ----

        # Base background with optional shake offset
        game_frame = background.copy()
        if shake_timer > 0:
            shift_x = random.randint(-9, 9)
            shift_y = random.randint(-6, 6)
            M = [[1, 0, shift_x], [0, 1, shift_y]]
            import numpy as np
            M = __import__("numpy").float32(M)
            game_frame = cv2.warpAffine(game_frame, M, (WIDTH, HEIGHT))

        # 2. Background splatters
        effects.draw_background(game_frame)

        # 3. Fruits & Bombs
        game.draw(game_frame)

        # 4. Juice splash particles
        effects.draw_foreground(game_frame)

        # 5. Blade trail
        blade.draw(game_frame)

        # 6. Floating combo texts
        renderer.draw_floating_texts(game_frame, game.floating_texts)

        # 7. Cursor glow
        renderer.draw_cursor(game_frame, finger)

        # 8. HUD
        renderer.draw_score_hud(game_frame, scoreboard.score, scoreboard.best, score_icon)
        renderer.draw_lives_hud(game_frame, scoreboard.lives)
        renderer.draw_multiplier_hud(game_frame, scoreboard.multiplier, scoreboard.multiplier_progress)

        fps = fps_counter.calculateFPS()
        renderer.draw_fps_badge(game_frame, fps)

        # 9. Flash overlay
        flash_fx.draw(game_frame)

        # 10. Toast
        toast.draw(game_frame)

        cv2.imshow("Fruit Slicer", game_frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break
        if key in (ord("p"), 27):   # P or ESC → pause
            if state == "PLAYING":
                state = "PAUSED"
        if key == ord("r"):
            if state == "OVER":
                game, scoreboard, effects, blade = make_fresh()
                state = "PLAYING"
                sound.play_music()

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()