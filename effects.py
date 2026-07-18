import cv2
import random


class Splash:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.life = 20

        self.particles = []

        for _ in range(15):

            self.particles.append([
                random.randint(-8, 8),
                random.randint(-8, 8)
            ])

    def draw(self, frame):

        for p in self.particles:

            px = self.x + p[0] * (20 - self.life)
            py = self.y + p[1] * (20 - self.life)

            cv2.circle(
                frame,
                (int(px), int(py)),
                4,
                (0, 255, 255),
                -1
            )

        self.life -= 1

    def alive(self):
        return self.life > 0