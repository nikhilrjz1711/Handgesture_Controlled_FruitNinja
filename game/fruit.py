import random
import cv2

from utils.image_loader import load_png
from utils.image_loader import overlay


fruit_images = [
    load_png("game_assets/fruits/apple.png"),
    load_png("game_assets/fruits/banana.png"),
    load_png("game_assets/fruits/orange.png"),
    load_png("game_assets/fruits/watermelon.png")
]


class Fruit:

    def __init__(self, width, height):

        self.size = 80

        self.image = random.choice(fruit_images)

        self.x = random.randint(100, width - 100)

        self.y = height + 100

        self.vx = random.randint(-4, 4)

        self.vy = random.randint(-23, -18)

        self.gravity = 0.45

        self.sliced = False

    def update(self):

        self.x += self.vx

        self.y += self.vy

        self.vy += self.gravity

    def draw(self, frame):

        if not self.sliced:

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

        distance = ((fx - cx) ** 2 + (fy - cy) ** 2) ** 0.5

        if distance < 45:

            self.sliced = True

            return True

        return False