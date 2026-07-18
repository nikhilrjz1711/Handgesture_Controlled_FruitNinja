import random

from utils.image_loader import load_png
from utils.image_loader import overlay


bomb_image = load_png(
    "game_assets/bomb/bomb.png"
)


class Bomb:

    def __init__(self, width, height):

        self.image = bomb_image

        self.x = random.randint(100, width - 100)

        self.y = height + 100

        self.vx = random.randint(-4, 4)

        self.vy = random.randint(-22, -17)

        self.gravity = 0.45

        self.hit = False

    def update(self):

        self.x += self.vx

        self.y += self.vy

        self.vy += self.gravity

    def draw(self, frame):

        if not self.hit:

            overlay(
                frame,
                self.image,
                int(self.x),
                int(self.y)
            )

    def collide(self, finger):

        if finger is None:
            return False

        fx, fy = finger

        cx = self.x + 40
        cy = self.y + 40

        d = ((fx - cx) ** 2 + (fy - cy) ** 2) ** 0.5

        if d < 40:

            self.hit = True

            return True

        return False