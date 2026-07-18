import cv2
import time


class Countdown:

    def run(self, frame):

        for text in ["3", "2", "1", "GO!"]:

            temp = frame.copy()

            cv2.putText(
                temp,
                text,
                (560, 360),
                cv2.FONT_HERSHEY_DUPLEX,
                4,
                (0, 255, 255),
                6
            )

            cv2.imshow("Virtual Fruit Ninja", temp)

            cv2.waitKey(1)

            time.sleep(1)