import random

from game.fruit import Fruit
from game.bomb import Bomb


class GameEngine:

    def __init__(self, width, height):

        self.width = width
        self.height = height

        self.fruits = []
        self.bombs = []

        self.spawn_counter = 0
        self.spawn_delay = 25

    def spawn_objects(self):

        self.spawn_counter += 1

        if self.spawn_counter >= self.spawn_delay:

            self.spawn_counter = 0

            # Spawn a fruit
            self.fruits.append(Fruit(self.width, self.height))

            # 25% chance of spawning a bomb
            if random.randint(1, 4) == 1:
                self.bombs.append(Bomb(self.width, self.height))

    def update(self):

        # Update fruits
        for fruit in self.fruits:
            fruit.update()

        # Update bombs
        for bomb in self.bombs:
            bomb.update()

        # Remove sliced or off-screen fruits
        self.fruits = [
            fruit for fruit in self.fruits
            if not fruit.sliced and fruit.y < self.height + 150
        ]

        # Remove hit or off-screen bombs
        self.bombs = [
            bomb for bomb in self.bombs
            if not bomb.hit and bomb.y < self.height + 150
        ]

    def draw(self, frame):

        for fruit in self.fruits:
            fruit.draw(frame)

        for bomb in self.bombs:
            bomb.draw(frame)

    def check_collisions(self, finger_position, scoreboard, sound):

        if finger_position is None:
            return

        # Fruit collision
        for fruit in self.fruits:
            if fruit.collide(finger_position):
                sound.play_slice()
                scoreboard.increase()

        # Bomb collision
        for bomb in self.bombs:
            if bomb.collide(finger_position):
                sound.play_explosion()
                scoreboard.lose_life()