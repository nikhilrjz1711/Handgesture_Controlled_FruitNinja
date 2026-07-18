import cv2
import random


class Splash:

    def __init__(self, x, y, color=(0, 255, 255)):

        self.x = x
        self.y = y

        self.life = 25

        self.color = color

        self.particles = []

        for _ in range(20):

            self.particles.append({

                "vx": random.uniform(-8, 8),
                "vy": random.uniform(-8, 8),

                "x": 0,
                "y": 0

            })

    def draw(self, frame):

        for p in self.particles:

            p["x"] += p["vx"]
            p["y"] += p["vy"]

            # Gravity
            p["vy"] += 0.25

            cv2.circle(

                frame,

                (
                    int(self.x + p["x"]),
                    int(self.y + p["y"])
                ),

                4,

                self.color,

                -1

            )

        self.life -= 1

    def alive(self):

        return self.life > 0