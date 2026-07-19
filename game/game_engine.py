"""
game_engine.py  –  Updated to match web version:
  • Combo system (3+ fruits within 350 ms → bonus + floating text)
  • Missed-fruit detection (fruits that fall off without being sliced)
  • Bomb hit → instant game-over (web parity)
  • Juice splash + splatter effects on slice
  • Floating combo text list exposed for renderer
"""

import random
import time

from game.fruit import Fruit
from game.bomb import Bomb


COMBO_WINDOW_MS = 350   # milliseconds – web: 350


class GameEngine:

    def __init__(self, width, height):
        self.width  = width
        self.height = height

        self.fruits = []
        self.bombs  = []

        self.spawn_counter = 0
        self.spawn_delay   = 25          # frames between spawns

        # Combo state
        self.combo_count      = 0
        self.combo_last_time  = 0.0      # seconds
        self.combo_positions  = []       # [(x, y), …]
        self.combo_fruit_types = []

        # Floating texts: [{x, y, text1, text2, life, vy, scale}, …]
        self.floating_texts = []

        # Toast queue for main loop to display
        self._toast_queue = []

    # ------------------------------------------------------------------
    # Spawning
    # ------------------------------------------------------------------

    def spawn_objects(self):
        self.spawn_counter += 1
        if self.spawn_counter >= self.spawn_delay:
            self.spawn_counter = 0
            self.fruits.append(Fruit(self.width, self.height))
            # ~22 % bomb chance (matches web CONFIG.bombChance ≈ 0.22)
            if random.randint(1, 5) == 1:
                self.bombs.append(Bomb(self.width, self.height))

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def update(self):
        for fruit in self.fruits:
            fruit.update()
        for bomb in self.bombs:
            bomb.update()

        # Prune sliced / off-screen fruits (keep for half animation)
        self.fruits = [
            f for f in self.fruits
            if (not f.sliced and f.y < self.height + 150)
            or (f.sliced and f.slice_time < 40)
        ]

        # Prune hit / off-screen bombs
        self.bombs = [
            b for b in self.bombs
            if not b.hit and b.y < self.height + 150
        ]

        # Update floating texts
        for ft in self.floating_texts:
            ft["y"]    += ft["vy"]
            ft["life"] -= 0.018
            if ft["scale"] < 1.0:
                ft["scale"] = min(1.0, ft["scale"] + 0.1)
        self.floating_texts = [ft for ft in self.floating_texts if ft["life"] > 0]

        # Check if combo window has closed
        now = time.time()
        if self.combo_count > 0 and (now - self.combo_last_time) * 1000 >= COMBO_WINDOW_MS:
            self._finalise_combo()

    # ------------------------------------------------------------------
    # Collision checking
    # ------------------------------------------------------------------

    def check_collisions(self, finger, scoreboard, sound, effects_manager):
        """
        Parameters
        ----------
        finger          : (x, y) or None
        scoreboard      : ScoreBoard
        sound           : SoundManager
        effects_manager : EffectsManager
        """
        if finger is None or scoreboard.game_over():
            # Even with no finger, check for missed fruits
            self._check_missed_fruits(scoreboard)
            return

        now = time.time()

        # --- Fruit collisions ---
        for fruit in self.fruits:
            if fruit.collide(finger):
                sound.play_slice()

                # Juice splash
                effects_manager.add_splash(
                    int(finger[0]), int(finger[1]), fruit.color_bgr
                )

                # Scoring
                levelled_up = scoreboard.increase()
                if levelled_up:
                    self._push_toast(f"Multiplier x{scoreboard.multiplier}!")

                # Combo tracking
                if (now - self.combo_last_time) * 1000 < COMBO_WINDOW_MS:
                    self.combo_count += 1
                else:
                    self._finalise_combo()
                    self.combo_count = 1
                    self.combo_positions  = []
                    self.combo_fruit_types = []

                self.combo_last_time = now
                self.combo_positions.append(finger)
                self.combo_fruit_types.append(fruit.type)

        # --- Bomb collisions ---
        for bomb in self.bombs:
            if bomb.collide(finger):
                sound.play_explosion()
                effects_manager.trigger_flash()
                effects_manager.trigger_shake()
                scoreboard.lose_life()   # instant game-over (web parity)
                return

        # --- Missed fruit check ---
        self._check_missed_fruits(scoreboard)

    # ------------------------------------------------------------------
    # Missed fruit
    # ------------------------------------------------------------------

    def _check_missed_fruits(self, scoreboard):
        """Detect fruits that fell off-screen without being sliced."""
        remove = []
        for i in range(len(self.fruits) - 1, -1, -1):
            fruit = self.fruits[i]
            if not fruit.sliced and fruit.y > self.height + 150 and fruit.vy > 0:
                scoreboard.miss_fruit()
                self._push_toast("Missed a fruit!")
                remove.append(i)
        for i in remove:
            self.fruits.pop(i)

    # ------------------------------------------------------------------
    # Combo finalisation
    # ------------------------------------------------------------------

    def _finalise_combo(self):
        if self.combo_count >= 3:
            bonus = self.combo_count
            # Show floating text at the average position of sliced fruits
            if self.combo_positions:
                avg_x = sum(p[0] for p in self.combo_positions) / len(self.combo_positions)
                avg_y = sum(p[1] for p in self.combo_positions) / len(self.combo_positions)
            else:
                avg_x, avg_y = self.width / 2, self.height / 2

            self._spawn_floating_text(
                avg_x, avg_y,
                f"{self.combo_count} FRUIT COMBO",
                f"+{bonus}"
            )
        self.combo_count       = 0
        self.combo_positions   = []
        self.combo_fruit_types = []

    # ------------------------------------------------------------------
    # Floating text
    # ------------------------------------------------------------------

    def _spawn_floating_text(self, x, y, text1, text2):
        self.floating_texts.append({
            "x":     x,
            "y":     y,
            "text1": text1,
            "text2": text2,
            "life":  1.0,
            "vy":    -1.2,
            "scale": 0.5,
        })

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------

    def draw(self, frame):
        for fruit in self.fruits:
            fruit.draw(frame)
        for bomb in self.bombs:
            bomb.draw(frame)

    # ------------------------------------------------------------------
    # Toast queue (main loop polls this)
    # ------------------------------------------------------------------

    def _push_toast(self, message):
        self._toast_queue.append(message)

    def pop_toasts(self):
        msgs = list(self._toast_queue)
        self._toast_queue.clear()
        return msgs