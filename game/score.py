"""
score.py  –  Clean data-only scoreboard with:
  • Multiplier system  (×1 → ×4, resets on missed fruit)
  • Best/high-score persistence via JSON file
  • No cv2.putText calls (all drawing delegated to renderer.py)
"""

import json
import os

_SAVE_PATH = os.path.join("game_assets", "highscore.json")


def _load_best():
    try:
        with open(_SAVE_PATH) as f:
            return int(json.load(f).get("best", 0))
    except (FileNotFoundError, ValueError, KeyError):
        return 0


def _save_best(score):
    try:
        os.makedirs(os.path.dirname(_SAVE_PATH), exist_ok=True)
        with open(_SAVE_PATH, "w") as f:
            json.dump({"best": score}, f)
    except OSError:
        pass


class ScoreBoard:

    MAX_MULTIPLIER = 4

    def __init__(self):
        self.score = 0
        self.lives = 3
        self.game_over_state = False

        # Multiplier
        self.multiplier = 1
        self.multiplier_progress = 0   # 0–100

        # High score
        self.best = _load_best()

        # New-best flag (set during game-over so renderer can highlight)
        self.is_new_best = False

    # ------------------------------------------------------------------
    # Core scoring
    # ------------------------------------------------------------------

    def increase(self):
        """Award score using current multiplier and advance multiplier progress."""
        if self.game_over_state:
            return
        self.score += self.multiplier

        self.multiplier_progress += 10
        if self.multiplier_progress >= 100:
            self.multiplier_progress = 0
            if self.multiplier < self.MAX_MULTIPLIER:
                self.multiplier += 1
                return True   # signal "multiplier increased" for toast
        return False

    def miss_fruit(self):
        """Called when a fruit falls off-screen without being sliced."""
        if self.game_over_state:
            return
        self.lives -= 1
        # Reset multiplier on miss
        self.multiplier = 1
        self.multiplier_progress = 0
        if self.lives <= 0:
            self.lives = 0
            self._end_game()

    def lose_life(self):
        """Generic life loss (bomb hit → instant game-over, web parity)."""
        if self.game_over_state:
            return
        self.lives = 0
        self._end_game()

    def combo_bonus(self, count):
        """Award bonus points for a combo and advance multiplier."""
        if self.game_over_state:
            return
        self.score += count
        self.multiplier_progress = min(100, self.multiplier_progress + 25)
        if self.multiplier_progress >= 100:
            self.multiplier_progress = 0
            if self.multiplier < self.MAX_MULTIPLIER:
                self.multiplier += 1

    def _end_game(self):
        self.game_over_state = True
        if self.score > self.best:
            self.best = self.score
            self.is_new_best = True
            _save_best(self.best)

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def game_over(self):
        return self.game_over_state