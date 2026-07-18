import time


class FPS:
    def __init__(self):
        self.previous_time = time.time()

    def calculateFPS(self):

        current_time = time.time()

        fps = 1 / (current_time - self.previous_time)

        self.previous_time = current_time

        return int(fps)