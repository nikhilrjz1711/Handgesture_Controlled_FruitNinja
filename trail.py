import cv2


class SwordTrail:

    def __init__(self):
        self.points = []

    def update(self, point):

        if point is not None:
            self.points.append(point)

        if len(self.points) > 15:
            self.points.pop(0)

    def draw(self, frame):

        for i in range(1, len(self.points)):

            cv2.line(
                frame,
                self.points[i - 1],
                self.points[i],
                (255, 255, 0),
                5
            )